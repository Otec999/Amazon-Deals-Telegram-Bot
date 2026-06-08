"""
⚙️ Configurazione del Bot Offerte Amazon
===========================================
Copia questo file come 'config.py' e modifica i valori.
"""

import os
from pathlib import Path

# ─── BOT TELEGRAM ───────────────────────────────────────────────────
BOT_TOKEN = os.environ.get("BOT_TOKEN", "IL_TUO_BOT_TOKEN_QUI")

# ─── CANALI TELEGRAM ────────────────────────────────────────────────
# Lista degli ID dei canali dove pubblicare le offerte
# (formato: @nomecanale o -1001234567890 per supergruppi)
CHANNEL_IDS = [
    "@tuo_canale_offerte",
    # Aggiungi altri canali qui
]

# Canale di moderazione (semi-auto mode) - opzionale
MODERATION_CHANNEL_ID = "@tuo_canale_moderazione"

# ─── AMAZON AFFILIATE ───────────────────────────────────────────────
# Il tuo tag associato Amazon (per link di affiliazione)
# Esempio: "tuo-tag-21"
AMAZON_ASSOCIATE_TAG = os.environ.get("AMAZON_TAG", "")

# ─── IMPOSTAZIONI OFFERTE ──────────────────────────────────────────
CHECK_INTERVAL = 30  # Minuti tra un controllo e l'altro

# Categorie Amazon da monitorare (IT = Amazon Italia)
AMAZON_DOMAIN = "amazon.it"
AMAZON_MARKETPLACE = "IT"

# Filtri prezzo (in EUR)
PRICE_FILTERS = {
    "min_price": 5.0,       # Prezzo minimo
    "max_price": 500.0,     # Prezzo massimo
    "min_discount": 20,     # Sconto minimo percentuale
    "max_discount": 80,     # Sconto massimo percentuale
}

# Categorie da monitorare
# (usa gli ID categoria Amazon)
CATEGORIES_TO_WATCH = [
    "electronics",      # Elettronica
    "computers",        # Informatica
    "home",             # Casa e cucina
    "sports",           # Sport e Outdoor
    "books",            # Libri
    "toys",             # Giochi e giocattoli
    "fashion",          # Moda
    "beauty",           # Bellezza
    "garden",           # Giardino e fai da te
    "food",             # Alimentari
]

# ─── MESSAGGI E FORMATTAZIONE ──────────────────────────────────────
# Template per i messaggi (usa {placeholder})
DEAL_MESSAGE_TEMPLATE = """{emoji} **{title}**

💰 ~~€{original_price:.2f}~~ **€{discounted_price:.2f}** (-{discount_percentage}%)

⭐ Valutazione: {rating}/5 ({reviews} recensioni)

{description}

🔗 [🛒 Acquista su Amazon]({affiliate_link})
"""

# Emoji per categoria
CATEGORY_EMOJIS = {
    "electronics": "💻",
    "computers": "🖥️",
    "home": "🏠",
    "sports": "⚽",
    "books": "📚",
    "toys": "🎮",
    "fashion": "👕",
    "beauty": "💄",
    "garden": "🌿",
    "food": "🍕",
}

# ─── PIANIFICAZIONE ─────────────────────────────────────────────────
# Orari di pubblicazione (formato 24h HH:MM)
POSTING_SCHEDULE = {
    "monday":    ["09:00", "12:00", "15:00", "18:00", "21:00"],
    "tuesday":   ["09:00", "12:00", "15:00", "18:00", "21:00"],
    "wednesday": ["09:00", "12:00", "15:00", "18:00", "21:00"],
    "thursday":  ["09:00", "12:00", "15:00", "18:00", "21:00"],
    "friday":    ["09:00", "12:00", "15:00", "18:00", "21:00"],
    "saturday":  ["10:00", "14:00", "17:00", "20:00"],
    "sunday":    ["10:00", "14:00", "17:00", "20:00"],
}

# ─── DATABASE ───────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
DATABASE_PATH = BASE_DIR / "data" / "deals.db"

# ─── LOGGING ────────────────────────────────────────────────────────
LOG_LEVEL = "INFO"
LOG_FILE = BASE_DIR / "logs" / "bot.log"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%d/%m/%Y %H:%M:%S"
