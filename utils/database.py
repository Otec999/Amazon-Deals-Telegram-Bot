"""
🗄️ Database SQLite per il Bot Offerte Amazon
===============================================
Gestisce lo storage persistente di offerte, canali, e statistiche.
"""

import sqlite3
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class DealsDatabase:
    """Gestione database SQLite per offerte Amazon."""

    def __init__(self, db_path: str):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    @contextmanager
    def _get_connection(self):
        """Context manager per connessioni sicure."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self):
        """Inizializza le tabelle del database."""
        with self._get_connection() as conn:
            conn.executescript("""
                -- Offerte pubblicate
                CREATE TABLE IF NOT EXISTS deals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asin TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    original_price REAL,
                    discounted_price REAL,
                    discount_percentage INTEGER,
                    currency TEXT DEFAULT 'EUR',
                    category TEXT,
                    rating REAL DEFAULT 0,
                    reviews_count INTEGER DEFAULT 0,
                    image_url TEXT,
                    product_url TEXT,
                    affiliate_url TEXT,
                    description TEXT,
                    published_at TIMESTAMP,
                    channel_id TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                -- Canali Telegram
                CREATE TABLE IF NOT EXISTS channels (
                    id TEXT PRIMARY KEY,
                    title TEXT,
                    username TEXT,
                    is_active INTEGER DEFAULT 1,
                    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                -- Statistiche pubblicazioni
                CREATE TABLE IF NOT EXISTS stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    deal_id INTEGER,
                    channel_id TEXT,
                    message_id INTEGER,
                    views_count INTEGER DEFAULT 0,
                    clicks_count INTEGER DEFAULT 0,
                    posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (deal_id) REFERENCES deals(id)
                );

                -- Log attività
                CREATE TABLE IF NOT EXISTS activity_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action TEXT NOT NULL,
                    details TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                -- Categorie monitorate
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    is_active INTEGER DEFAULT 1,
                    last_checked TIMESTAMP
                );

                -- Indici
                CREATE INDEX IF NOT EXISTS idx_deals_asin ON deals(asin);
                CREATE INDEX IF NOT EXISTS idx_deals_status ON deals(status);
                CREATE INDEX IF NOT EXISTS idx_deals_category ON deals(category);
                CREATE INDEX IF NOT EXISTS idx_deals_published ON deals(published_at);
                CREATE INDEX IF NOT EXISTS idx_stats_posted ON stats(posted_at);
            """)
            logger.info("Database inizializzato con successo")

    # ─── DEALS (Offerte) ─────────────────────────────────────────────

    def save_deal(self, deal_data: Dict[str, Any]) -> Optional[int]:
        """Salva una nuova offerta o aggiorna se esiste."""
        with self._get_connection() as conn:
            cursor = conn.execute("""
                INSERT INTO deals (
                    asin, title, original_price, discounted_price,
                    discount_percentage, currency, category, rating,
                    reviews_count, image_url, product_url, affiliate_url,
                    description, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(asin) DO UPDATE SET
                    title = excluded.title,
                    original_price = excluded.original_price,
                    discounted_price = excluded.discounted_price,
                    discount_percentage = excluded.discount_percentage,
                    rating = excluded.rating,
                    reviews_count = excluded.reviews_count,
                    status = excluded.status
                RETURNING id
            """, (
                deal_data.get("asin"),
                deal_data.get("title"),
                deal_data.get("original_price"),
                deal_data.get("discounted_price"),
                deal_data.get("discount_percentage"),
                deal_data.get("currency", "EUR"),
                deal_data.get("category"),
                deal_data.get("rating", 0),
                deal_data.get("reviews_count", 0),
                deal_data.get("image_url"),
                deal_data.get("product_url"),
                deal_data.get("affiliate_url"),
                deal_data.get("description"),
                deal_data.get("status", "pending"),
            ))
            return cursor.fetchone()[0]

    def get_pending_deals(self, limit: int = 10) -> List[Dict]:
        """Recupera offerte in attesa di pubblicazione."""
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT * FROM deals
                WHERE status = 'pending'
                ORDER BY discount_percentage DESC
                LIMIT ?
            """, (limit,)).fetchall()
            return [dict(row) for row in rows]

    def mark_deal_published(self, deal_id: int, channel_id: str, message_id: int = None):
        """Segna un'offerta come pubblicata."""
        with self._get_connection() as conn:
            conn.execute("""
                UPDATE deals
                SET status = 'published', published_at = CURRENT_TIMESTAMP,
                    channel_id = ?
                WHERE id = ?
            """, (channel_id, deal_id))
            conn.execute("""
                INSERT INTO stats (deal_id, channel_id, message_id)
                VALUES (?, ?, ?)
            """, (deal_id, channel_id, message_id))

    def mark_deal_skipped(self, deal_id: int, reason: str = "no_discount"):
        """Segna un'offerta come saltata."""
        with self._get_connection() as conn:
            conn.execute("""
                UPDATE deals SET status = ? WHERE id = ?
            """, (f"skipped_{reason}", deal_id))

    def deal_exists(self, asin: str) -> bool:
        """Verifica se un'offerta esiste già."""
        with self._get_connection() as conn:
            result = conn.execute(
                "SELECT 1 FROM deals WHERE asin = ?", (asin,)
            ).fetchone()
            return result is not None

    # ─── CANALI ──────────────────────────────────────────────────────

    def add_channel(self, channel_id: str, title: str = None, username: str = None):
        """Aggiunge un canale alla lista."""
        with self._get_connection() as conn:
            conn.execute("""
                INSERT INTO channels (id, title, username)
                VALUES (?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title = COALESCE(NULLIF(?, ''), channels.title),
                    username = COALESCE(NULLIF(?, ''), channels.username),
                    is_active = 1
            """, (channel_id, title, username, title, username))

    def remove_channel(self, channel_id: str):
        """Disattiva un canale."""
        with self._get_connection() as conn:
            conn.execute(
                "UPDATE channels SET is_active = 0 WHERE id = ?",
                (channel_id,)
            )

    def get_active_channels(self) -> List[Dict]:
        """Recupera tutti i canali attivi."""
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT * FROM channels WHERE is_active = 1
            """).fetchall()
            return [dict(row) for row in rows]

    # ─── STATISTICHE ─────────────────────────────────────────────────

    def get_stats(self) -> Dict[str, Any]:
        """Recupera statistiche generali."""
        with self._get_connection() as conn:
            stats = {}

            # Offerte totali
            stats["total_deals"] = conn.execute(
                "SELECT COUNT(*) FROM deals"
            ).fetchone()[0]

            # Offerte pubblicate oggi
            stats["today_deals"] = conn.execute("""
                SELECT COUNT(*) FROM deals
                WHERE DATE(published_at) = DATE('now')
            """).fetchone()[0]

            # Offerte in attesa
            stats["pending_deals"] = conn.execute("""
                SELECT COUNT(*) FROM deals WHERE status = 'pending'
            """).fetchone()[0]

            # Sconto medio
            stats["avg_discount"] = conn.execute("""
                SELECT COALESCE(AVG(discount_percentage), 0)
                FROM deals WHERE status = 'published'
            """).fetchone()[0]

            # Canali attivi
            stats["active_channels"] = conn.execute("""
                SELECT COUNT(*) FROM channels WHERE is_active = 1
            """).fetchone()[0]

            # Messaggi pubblicati oggi
            stats["today_posts"] = conn.execute("""
                SELECT COUNT(*) FROM stats
                WHERE DATE(posted_at) = DATE('now')
            """).fetchone()[0]

            # Top categoria
            top_cat = conn.execute("""
                SELECT category, COUNT(*) as cnt FROM deals
                WHERE status = 'published'
                GROUP BY category ORDER BY cnt DESC LIMIT 1
            """).fetchone()
            stats["top_category"] = dict(top_cat) if top_cat else None

            return stats

    # ─── LOG ATTIVITÀ ────────────────────────────────────────────────

    def log_activity(self, action: str, details: str = None):
        """Registra un'attività nel log."""
        with self._get_connection() as conn:
            conn.execute("""
                INSERT INTO activity_log (action, details)
                VALUES (?, ?)
            """, (action, details))

    def get_recent_activity(self, limit: int = 20) -> List[Dict]:
        """Recupera attività recenti."""
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT * FROM activity_log
                ORDER BY created_at DESC LIMIT ?
            """, (limit,)).fetchall()
            return [dict(row) for row in rows]

    # ─── CATEGORIE ───────────────────────────────────────────────────

    def get_active_categories(self) -> List[str]:
        """Recupera le categorie attive."""
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT name FROM categories WHERE is_active = 1
            """).fetchall()
            return [row["name"] for row in rows]

    def add_category(self, name: str):
        """Aggiunge una categoria da monitorare."""
        with self._get_connection() as conn:
            conn.execute("""
                INSERT INTO categories (name) VALUES (?)
                ON CONFLICT(name) DO UPDATE SET is_active = 1
            """, (name,))
