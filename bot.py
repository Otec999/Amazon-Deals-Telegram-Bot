#!/usr/bin/env python3
"""
🤖 Amazon Deals Telegram Bot
===============================
Bot automatico per pubblicare offerte Amazon
nei tuoi canali Telegram italiani.

Developed with ❤️ for Italian Telegram channels
"""

import sys
import os
import logging
import asyncio
import json
from datetime import datetime
from typing import Optional, Dict, List, Any
from pathlib import Path

# Aggiungi la directory corrente al path
sys.path.insert(0, str(Path(__file__).parent))

# ─── Configurazione logging ─────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%d/%m/%Y %H:%M:%S",
)
logger = logging.getLogger("AmazonDealsBot")

# ─── Tenta import configurazione ───────────────────────────────────
try:
    from config import (
        BOT_TOKEN,
        CHANNEL_IDS,
        MODERATION_CHANNEL_ID,
        AMAZON_ASSOCIATE_TAG,
        CHECK_INTERVAL,
        AMAZON_DOMAIN,
        PRICE_FILTERS,
        CATEGORIES_TO_WATCH,
        CATEGORY_EMOJIS,
        DEAL_MESSAGE_TEMPLATE,
        POSTING_SCHEDULE,
        DATABASE_PATH,
    )
    logger.info("✅ Configurazione caricata")
except ImportError as e:
    logger.error(f"❌ Errore caricamento config.py: {e}")
    logger.error("Copia config.example.py in config.py e modificalo!")
    sys.exit(1)
except Exception as e:
    logger.error(f"❌ Errore nella configurazione: {e}")
    sys.exit(1)

# ─── Import dipendenze ─────────────────────────────────────────────
try:
    from telegram import (
        Update,
        InlineKeyboardButton,
        InlineKeyboardMarkup,
        BotCommand,
    )
    from telegram.ext import (
        Application,
        CommandHandler,
        CallbackQueryHandler,
        MessageHandler,
        filters,
        ContextTypes,
        ConversationHandler,
    )
    from telegram.constants import ParseMode
except ImportError:
    logger.error("❌ python-telegram-bot non installato!")
    logger.error("Esegui: pip install python-telegram-bot>=20.0")
    sys.exit(1)

# ─── Import moduli del bot ─────────────────────────────────────────
from deals.fetcher import AmazonDealsFetcher
from deals.formatter import DealFormatter
from deals.scheduler import DealScheduler
from utils.database import DealsDatabase
from utils.helpers import (
    is_good_deal,
    build_affiliate_url,
    format_price,
)

# ─── Stati per ConversationHandler ─────────────────────────────────
SELECTING_CATEGORY, CONFIRMING_DEAL, AWAITING_KEYWORD = range(3)

# ─── Modalità operative ─────────────────────────────────────────────
MODE_AUTO = "auto"
MODE_SEMI_AUTO = "semi_auto"
MODE_MANUAL = "manual"


class AmazonDealsBot:
    """
    Bot principale per la pubblicazione di offerte Amazon.
    """

    def __init__(self):
        # Verifica token
        if not BOT_TOKEN or BOT_TOKEN == "IL_TUO_BOT_TOKEN_QUI":
            logger.error("❌ BOT_TOKEN non configurato!")
            logger.error("Modifica config.py o imposta variabile ambiente BOT_TOKEN")
            sys.exit(1)

        self.bot_token = BOT_TOKEN
        self.channel_ids = CHANNEL_IDS
        self.moderation_channel = MODERATION_CHANNEL_ID

        # Modalità operativa
        self.mode = MODE_AUTO  # default: auto

        # Inizializza componenti
        self.db = DealsDatabase(str(DATABASE_PATH))
        self.fetcher = AmazonDealsFetcher(
            associate_tag=AMAZON_ASSOCIATE_TAG,
            domain=AMAZON_DOMAIN,
        )
        self.formatter = DealFormatter(
            template=DEAL_MESSAGE_TEMPLATE,
            category_emojis=CATEGORY_EMOJIS,
        )
        self.scheduler = DealScheduler(
            schedule=POSTING_SCHEDULE,
        )

        # Coda offerte da pubblicare
        self.deal_queue: List[Dict[str, Any]] = []
        self.current_deal_index = 0

        # Registra callback scheduler
        self.scheduler.on_post(self._scheduled_post)
        self.scheduler.on_check(self._check_new_deals)

        logger.info("🤖 Amazon Deals Bot inizializzato")

    async def _scheduled_post(self) -> bool:
        """
        Callback per pubblicazione programmata.
        """
        try:
            if not self.channel_ids:
                logger.warning("Nessun canale configurato per la pubblicazione")
                return False

            if self.mode == MODE_MANUAL:
                logger.info("Modalità manuale - pubblicazione automatica saltata")
                return False

            # Trova la prossima offerta da pubblicare
            deal = await self._get_next_deal()
            if not deal:
                logger.info("Nessuna offerta disponibile, controllo nuove offerte...")
                await self._check_new_deals()
                deal = await self._get_next_deal()
                if not deal:
                    logger.warning("Ancora nessuna offerta disponibile")
                    return False

            if self.mode == MODE_SEMI_AUTO:
                # Invia al canale di moderazione
                await self._send_to_moderation(deal)
                return True
            else:
                # Pubblica direttamente
                success = await self._publish_deal_to_channels(deal)
                return success

        except Exception as e:
            logger.error(f"Errore pubblicazione programmata: {e}")
            return False

    async def _check_new_deals(self):
        """
        Controlla nuove offerte e le aggiunge al database.
        """
        logger.info("🔍 Controllo nuove offerte Amazon...")
        try:
            new_count = 0

            # Recupera offerte da tutte le categorie
            for category in CATEGORIES_TO_WATCH:
                try:
                    deals = self.fetcher.fetch_deals_by_category(category, max_deals=10)
                    for deal in deals:
                        deal["category"] = category

                        # Applica filtri
                        if not is_good_deal(deal, PRICE_FILTERS):
                            continue

                        # Salva nel database se non esiste già
                        if not self.db.deal_exists(deal.get("asin", "")):
                            deal_id = self.db.save_deal(deal)
                            if deal_id:
                                new_count += 1
                                self.deal_queue.append(deal)
                                logger.debug(f"Nuova offerta salvata: {deal.get('title', '?')}")

                except Exception as e:
                    logger.error(f"Errore controllo categoria {category}: {e}")
                    continue

            # Recupera anche le migliori offerte del giorno
            try:
                best_deals = self.fetcher.get_todays_best_deals()
                for deal in best_deals:
                    if not self.db.deal_exists(deal.get("asin", "")):
                        if is_good_deal(deal, PRICE_FILTERS):
                            deal_id = self.db.save_deal(deal)
                            if deal_id:
                                new_count += 1
                                self.deal_queue.append(deal)
            except Exception as e:
                logger.error(f"Errore recupero best deals: {e}")

            if new_count > 0:
                logger.info(f"✅ Trovate {new_count} nuove offerte!")
                self.db.log_activity("check_deals", f"Trovate {new_count} nuove offerte")
            else:
                logger.debug("Nessuna nuova offerta trovata")

        except Exception as e:
            logger.error(f"Errore controllo offerte: {e}")

    async def _get_next_deal(self) -> Optional[Dict[str, Any]]:
        """
        Recupera la prossima offerta da pubblicare.
        """
        # Prima controlla la coda in memoria
        if self.deal_queue:
            return self.deal_queue.pop(0)

        # Poi controlla il database
        pending = self.db.get_pending_deals(limit=5)
        if pending:
            return pending[0]

        return None

    async def _publish_deal_to_channels(self, deal: Dict[str, Any]) -> bool:
        """
        Pubblica un'offerta in tutti i canali configurati.
        """
        try:
            # Formatta il messaggio
            message = self.formatter.format_deal_message(deal)
            if not message:
                logger.warning("Messaggio vuoto, pubblicazione saltata")
                return False

            # Prepara la keyboard
            keyboard = self._get_deal_keyboard(deal)

            published_count = 0
            for channel_id in self.channel_ids:
                try:
                    if deal.get("image_url"):
                        # Invia con foto
                        sent = await self.application.bot.send_photo(
                            chat_id=channel_id,
                            photo=deal["image_url"],
                            caption=message,
                            parse_mode=ParseMode.MARKDOWN,
                            reply_markup=keyboard,
                        )
                    else:
                        # Solo testo
                        sent = await self.application.bot.send_message(
                            chat_id=channel_id,
                            text=message,
                            parse_mode=ParseMode.MARKDOWN,
                            reply_markup=keyboard,
                            disable_web_page_preview=False,
                        )

                    # Salva nel database
                    deal_id = deal.get("id")
                    if deal_id:
                        self.db.mark_deal_published(
                            deal_id=deal_id,
                            channel_id=channel_id,
                            message_id=sent.message_id,
                        )

                    published_count += 1
                    logger.info(f"✅ Pubblicata offerta su {channel_id}")

                except Exception as e:
                    logger.error(f"❌ Errore pubblicazione su {channel_id}: {e}")

            if published_count > 0:
                self.db.log_activity(
                    "publish_deal",
                    f"Pubblicata offerta '{deal.get('title', '?')}' in {published_count} canali"
                )
                return True

            return False

        except Exception as e:
            logger.error(f"Errore pubblicazione offerta: {e}")
            return False

    async def _send_to_moderation(self, deal: Dict[str, Any]):
        """
        Invia offerta al canale di moderazione per approvazione.
        """
        if not self.moderation_channel:
            logger.warning("Canale di moderazione non configurato")
            # Pubblica direttamente
            await self._publish_deal_to_channels(deal)
            return

        try:
            preview = self.formatter.format_deal_preview(deal)
            keyboard = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("✅ Approva", callback_data=f"approve_{deal.get('asin', '')}"),
                    InlineKeyboardButton("❌ Salta", callback_data=f"skip_{deal.get('asin', '')}"),
                ],
                [
                    InlineKeyboardButton("📋 Dettagli", callback_data=f"detail_{deal.get('asin', '')}"),
                ],
            ])

            await self.application.bot.send_message(
                chat_id=self.moderation_channel,
                text=preview,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=keyboard,
            )

            logger.info(f"📋 Offerta inviata a moderazione: {deal.get('title', '?')}")

        except Exception as e:
            logger.error(f"Errore invio moderazione: {e}")

    def _get_deal_keyboard(self, deal: Dict[str, Any]) -> InlineKeyboardMarkup:
        """
        Crea tastiera inline per l'offerta.
        """
        keyboard = [
            [InlineKeyboardButton("🛒 Acquista su Amazon", url=deal.get("affiliate_url", deal.get("product_url", "#")))]
        ]
        return InlineKeyboardMarkup(keyboard)

    # ═══════════════════════════════════════════════════════════════
    # HANDLER TELEGRAM
    # ═══════════════════════════════════════════════════════════════

    async def cmd_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler per /start."""
        user = update.effective_user
        welcome = (
            f"🛒 Ciao {user.first_name}! Benvenuto nel **Bot Offerte Amazon**! 🇮🇹\n\n"
            f"Questo bot cerca automaticamente le migliori offerte su Amazon "
            f"e le pubblica nei tuoi canali Telegram.\n\n"
            f"**Stato attuale:**\n"
            f"• Modalità: `{self.mode.upper()}`\n"
            f"• Canali configurati: `{len(self.channel_ids)}`\n"
            f"• Offerte in coda: `{len(self.deal_queue)}`\n\n"
            f"Usa /help per vedere tutti i comandi disponibili."
        )
        await update.message.reply_text(welcome, parse_mode=ParseMode.MARKDOWN)

    async def cmd_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler per /help."""
        help_text = self.formatter.format_help_message()
        await update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)

    async def cmd_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler per /status - mostra statistiche."""
        stats = self.db.get_stats()
        scheduler_stats = self.scheduler.get_stats()

        # Combina statistiche
        stats.update({
            "mode": self.mode.upper(),
            "queue_size": len(self.deal_queue),
            "scheduler_running": scheduler_stats.get("is_running", False),
            "scheduler_paused": scheduler_stats.get("is_paused", False),
            "next_post": scheduler_stats.get("next_post", "N/D"),
            "last_post": scheduler_stats.get("last_post", "Mai"),
        })

        message = (
            f"📊 **STATUS BOT OFFERTE AMAZON**\n\n"
            f"🤖 Modalità: `{stats['mode']}`\n"
            f"🔄 Scheduler: {'▶️ Attivo' if stats['scheduler_running'] else '⏹️ Fermo'}\n"
            f"⏸️ In pausa: {'Sì' if stats['scheduler_paused'] else 'No'}\n"
            f"📦 Offerte totali: **{stats.get('total_deals', 0)}**\n"
            f"📅 Offerte oggi: **{stats.get('today_deals', 0)}**\n"
            f"⏳ In coda: **{stats['queue_size']}**\n"
            f"📉 Sconto medio: **{stats.get('avg_discount', 0):.1f}%**\n"
            f"📤 Post oggi: **{stats.get('today_posts', 0)}**\n"
            f"📢 Canali attivi: **{stats.get('active_channels', 0)}**\n"
            f"⏰ Prossimo post: `{stats['next_post']}`\n"
            f"🕐 Ultimo post: `{stats['last_post']}`\n"
        )

        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

    async def cmd_post_now(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler per /post_now - pubblica un'offerta ora."""
        await update.message.reply_text("🔍 Cerco un'offerta da pubblicare...")

        success = await self._scheduled_post()
        if success:
            await update.message.reply_text("✅ Offerta pubblicata con successo!")
        else:
            await update.message.reply_text(
                "❌ Nessuna offerta disponibile al momento.\n"
                "Prova /search per cercare offerte specifiche.",
            )

    async def cmd_pause(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler per /pause."""
        self.scheduler.pause()
        await update.message.reply_text(
            "⏸️ **Pubblicazioni in pausa!**\n"
            "Usa /resume per riprendere.",
            parse_mode=ParseMode.MARKDOWN,
        )

    async def cmd_resume(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler per /resume."""
        self.scheduler.resume()
        await update.message.reply_text(
            "▶️ **Pubblicazioni riprese!**",
            parse_mode=ParseMode.MARKDOWN,
        )

    async def cmd_add_channel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler per /add_channel <ID>."""
        if not context.args:
            await update.message.reply_text(
                "⚠️ Usa: `/add_channel @nomecanale`\n"
                "oppure: `/add_channel -1001234567890`",
                parse_mode=ParseMode.MARKDOWN,
            )
            return

        channel_id = context.args[0]
        if channel_id not in self.channel_ids:
            self.channel_ids.append(channel_id)
            self.db.add_channel(channel_id, username=channel_id)
            await update.message.reply_text(
                f"✅ Canale `{channel_id}` aggiunto!",
                parse_mode=ParseMode.MARKDOWN,
            )
        else:
            await update.message.reply_text(
                f"ℹ️ Canale `{channel_id}` già presente.",
                parse_mode=ParseMode.MARKDOWN,
            )

    async def cmd_remove_channel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler per /remove_channel <ID>."""
        if not context.args:
            await update.message.reply_text(
                "⚠️ Usa: `/remove_channel @nomecanale`",
                parse_mode=ParseMode.MARKDOWN,
            )
            return

        channel_id = context.args[0]
        if channel_id in self.channel_ids:
            self.channel_ids.remove(channel_id)
            self.db.remove_channel(channel_id)
            await update.message.reply_text(
                f"✅ Canale `{channel_id}` rimosso!",
                parse_mode=ParseMode.MARKDOWN,
            )
        else:
            await update.message.reply_text(
                f"❌ Canale `{channel_id}` non trovato.",
                parse_mode=ParseMode.MARKDOWN,
            )

    async def cmd_categories(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler per /categories."""
        message = "📂 **Categorie monitorate:**\n\n"
        for cat in CATEGORIES_TO_WATCH:
            emoji = CATEGORY_EMOJIS.get(cat, "🛒")
            message += f"{emoji} {cat.capitalize()}\n"

        message += f"\n_Per cambiare le categorie, modifica il file `config.py`_"
        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

    async def cmd_search(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler per /search <keyword>."""
        if not context.args:
            await update.message.reply_text(
                "⚠️ Usa: `/search parola chiave`\n"
                "Esempio: `/search smartphone`",
                parse_mode=ParseMode.MARKDOWN,
            )
            return

        keyword = " ".join(context.args)
        await update.message.reply_text(f"🔍 Cerco offerte per '{keyword}'...")

        deals = self.fetcher.search_deals_by_keyword(keyword, max_results=5)
        if not deals:
            await update.message.reply_text(
                f"❌ Nessuna offerta trovata per '{keyword}'",
                parse_mode=ParseMode.MARKDOWN,
            )
            return

        # Mostra risultati
        for i, deal in enumerate(deals[:3], 1):
            message = self.formatter.format_deal_message(deal, template="compact")
            keyboard = self._get_deal_keyboard(deal)

            try:
                if deal.get("image_url"):
                    await update.message.reply_photo(
                        photo=deal["image_url"],
                        caption=message,
                        parse_mode=ParseMode.MARKDOWN,
                        reply_markup=keyboard,
                    )
                else:
                    await update.message.reply_text(
                        text=message,
                        parse_mode=ParseMode.MARKDOWN,
                        reply_markup=keyboard,
                    )
            except Exception as e:
                logger.error(f"Errore invio risultato ricerca: {e}")

        if len(deals) > 3:
            await update.message.reply_text(
                f"_...e altre {len(deals) - 3} offerte trovate_",
                parse_mode=ParseMode.MARKDOWN,
            )

    async def cmd_settings(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler per /settings."""
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(
                f"{'✅' if self.mode == MODE_AUTO else '⬜'} Auto",
                callback_data="mode_auto"
            )],
            [InlineKeyboardButton(
                f"{'✅' if self.mode == MODE_SEMI_AUTO else '⬜'} Semi-Auto",
                callback_data="mode_semi"
            )],
            [InlineKeyboardButton(
                f"{'✅' if self.mode == MODE_MANUAL else '⬜'} Manuale",
                callback_data="mode_manual"
            )],
            [InlineKeyboardButton("📊 Statistiche", callback_data="stats")],
            [InlineKeyboardButton("🔄 Controlla offerte ora", callback_data="check_now")],
        ])

        await update.message.reply_text(
            "⚙️ **Impostazioni Bot**\n\n"
            f"Modalità attuale: **{self.mode.upper()}**\n"
            f"Stato: {'▶️ Attivo' if not self.scheduler.is_paused else '⏸️ In pausa'}\n"
            f"Canali: {len(self.channel_ids)}\n"
            f"Offerte in coda: {len(self.deal_queue)}\n\n"
            "_Seleziona una modalità:_",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=keyboard,
        )

    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handler per i callback dei pulsanti inline.
        """
        query = update.callback_query
        await query.answer()

        data = query.data

        # ── Cambio modalità ──
        if data == "mode_auto":
            self.mode = MODE_AUTO
            await query.edit_message_text("✅ **Modalità AUTO attivata!**\nLe offerte verranno pubblicate automaticamente.", parse_mode=ParseMode.MARKDOWN)

        elif data == "mode_semi":
            self.mode = MODE_SEMI_AUTO
            if self.moderation_channel:
                await query.edit_message_text(
                    "✅ **Modalità SEMI-AUTO attivata!**\n"
                    "Le offerte verranno inviate al canale di moderazione per approvazione.",
                    parse_mode=ParseMode.MARKDOWN,
                )
            else:
                await query.edit_message_text(
                    "⚠️ **Canale di moderazione non configurato!**\n"
                    "Imposta MODERATION_CHANNEL_ID in config.py",
                    parse_mode=ParseMode.MARKDOWN,
                )

        elif data == "mode_manual":
            self.mode = MODE_MANUAL
            await query.edit_message_text(
                "✅ **Modalità MANUALE attivata!**\n"
                "Usa /post_now per pubblicare offerte.",
                parse_mode=ParseMode.MARKDOWN,
            )

        # ── Statistiche ──
        elif data == "stats":
            stats = self.db.get_stats()
            scheduler_stats = self.scheduler.get_stats()
            message = (
                f"📊 **STATISTICHE**\n\n"
                f"📦 Offerte totali: {stats.get('total_deals', 0)}\n"
                f"📅 Offerte oggi: {stats.get('today_deals', 0)}\n"
                f"⏳ In attesa: {stats.get('pending_deals', 0)}\n"
                f"📉 Sconto medio: {stats.get('avg_discount', 0):.1f}%\n"
                f"📤 Post oggi: {stats.get('today_posts', 0)}\n"
                f"📢 Canali attivi: {stats.get('active_channels', 0)}\n"
                f"⏰ Prossimo post: {scheduler_stats.get('next_post', 'N/D')}\n"
                f"🕐 Ultimo post: {scheduler_stats.get('last_post', 'Mai')}\n"
            )
            await query.edit_message_text(message, parse_mode=ParseMode.MARKDOWN)

        # ── Controllo ora ──
        elif data == "check_now":
            await query.edit_message_text("🔍 Controllo nuove offerte in corso...")
            await self._check_new_deals()
            await query.edit_message_text(
                f"✅ Controllo completato!\n"
                f"Offerte in coda: {len(self.deal_queue)}",
                parse_mode=ParseMode.MARKDOWN,
            )

        # ── Moderazione: approva ──
        elif data.startswith("approve_"):
            asin = data.replace("approve_", "")
            deal = self._find_deal_by_asin(asin)
            if deal:
                success = await self._publish_deal_to_channels(deal)
                if success:
                    await query.edit_message_text(
                        f"✅ Offerta approvata e pubblicata!",
                        parse_mode=ParseMode.MARKDOWN,
                    )
                else:
                    await query.edit_message_text(
                        "❌ Errore durante la pubblicazione",
                        parse_mode=ParseMode.MARKDOWN,
                    )
            else:
                await query.edit_message_text(
                    "❌ Offerta non trovata nel database",
                    parse_mode=ParseMode.MARKDOWN,
                )

        # ── Moderazione: salta ──
        elif data.startswith("skip_"):
            asin = data.replace("skip_", "")
            deal = self._find_deal_by_asin(asin)
            if deal and deal.get("id"):
                self.db.mark_deal_skipped(deal["id"], "moderator_skip")
            await query.edit_message_text(
                "⏭️ Offerta saltata.",
                parse_mode=ParseMode.MARKDOWN,
            )

        # ── Moderazione: dettagli ──
        elif data.startswith("detail_"):
            asin = data.replace("detail_", "")
            deal = self._find_deal_by_asin(asin)
            if deal:
                full_message = self.formatter.format_deal_message(deal)
                await query.message.reply_text(
                    f"📋 **Dettaglio offerta**\n\n{full_message}",
                    parse_mode=ParseMode.MARKDOWN,
                )

    def _find_deal_by_asin(self, asin: str) -> Optional[Dict[str, Any]]:
        """Cerca un'offerta per ASIN nella coda o database."""
        for deal in self.deal_queue:
            if deal.get("asin") == asin:
                return deal
        pending = self.db.get_pending_deals(limit=50)
        for deal in pending:
            if deal.get("asin") == asin:
                return deal
        return None

    # ═══════════════════════════════════════════════════════════════
    # AVVIO BOT
    # ═══════════════════════════════════════════════════════════════

    async def setup_commands(self, app: Application):
        """Imposta i comandi del bot."""
        commands = [
            BotCommand("start", "Avvia il bot"),
            BotCommand("help", "Mostra aiuto"),
            BotCommand("status", "Statistiche e stato"),
            BotCommand("post_now", "Pubblica un'offerta ora"),
            BotCommand("pause", "Metti in pausa"),
            BotCommand("resume", "Riprendi pubblicazione"),
            BotCommand("add_channel", "Aggiungi un canale"),
            BotCommand("remove_channel", "Rimuovi un canale"),
            BotCommand("categories", "Categorie disponibili"),
            BotCommand("search", "Cerca offerte"),
            BotCommand("settings", "Impostazioni"),
        ]
        await app.bot.set_my_commands(commands)

    async def start_scheduler(self, app: Application):
        """Avvia lo scheduler in background."""
        self.application = app
        asyncio.create_task(self.scheduler.run_scheduler())
        logger.info("✅ Scheduler avviato in background")

        # Primo controllo immediato
        await self._check_new_deals()

    def run(self):
        """Avvia il bot."""
        print("=" * 60)
        print("  🛒 Amazon Deals Telegram Bot v1.0")
        print("  Pubblica offerte Amazon nei tuoi canali!")
        print("  🇮🇹 Made for Italian Telegram channels")
        print("=" * 60)

        # Crea l'applicazione
        app = Application.builder().token(self.bot_token).build()
        self.application = app

        # Registra handler comandi
        app.add_handler(CommandHandler("start", self.cmd_start))
        app.add_handler(CommandHandler("help", self.cmd_help))
        app.add_handler(CommandHandler("status", self.cmd_status))
        app.add_handler(CommandHandler("post_now", self.cmd_post_now))
        app.add_handler(CommandHandler("pause", self.cmd_pause))
        app.add_handler(CommandHandler("resume", self.cmd_resume))
        app.add_handler(CommandHandler("add_channel", self.cmd_add_channel))
        app.add_handler(CommandHandler("remove_channel", self.cmd_remove_channel))
        app.add_handler(CommandHandler("categories", self.cmd_categories))
        app.add_handler(CommandHandler("search", self.cmd_search))
        app.add_handler(CommandHandler("settings", self.cmd_settings))

        # Handler per callback query
        app.add_handler(CallbackQueryHandler(self.button_handler))

        # Setup comandi e scheduler
        async def post_init(app: Application):
            await self.setup_commands(app)
            await self.start_scheduler(app)
            logger.info("✅ Bot inizializzato e pronto!")

        app.post_init = post_init

        # Avvia con messaggio
        print("\n✅ Bot avviato! Premi Ctrl+C per fermare.")
        print(f"   Canali configurati: {len(self.channel_ids)}")
        print(f"   Modalità: {self.mode.upper()}")
        print(f"   Categorie: {len(CATEGORIES_TO_WATCH)}")
        print("=" * 60)

        app.run_polling(allowed_updates=Update.ALL_TYPES)


# ─── ENTRY POINT ─────────────────────────────────────────────────────

def main():
    """Punto di ingresso principale."""
    bot = AmazonDealsBot()
    bot.run()


if __name__ == "__main__":
    main()
