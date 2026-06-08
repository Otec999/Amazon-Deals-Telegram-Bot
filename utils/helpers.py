"""
🔧 Funzioni di supporto per il Bot Offerte Amazon
===================================================
"""

import re
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import random

logger = logging.getLogger(__name__)


def format_price(price: float, currency: str = "EUR") -> str:
    """Formatta il prezzo in formato europeo."""
    if price is None:
        return "N/D"

    if currency == "EUR":
        return f"€{price:.2f}".replace(".", ",")
    elif currency == "USD":
        return f"${price:.2f}"
    else:
        return f"{price:.2f} {currency}"


def format_discount(discount_percentage: int) -> str:
    """Formatta la percentuale di sconto."""
    if not discount_percentage:
        return ""
    return f"-{discount_percentage}%"


def calculate_discount(original: float, discounted: float) -> int:
    """Calcola la percentuale di sconto."""
    if not original or not discounted or original <= 0:
        return 0
    return int(((original - discounted) / original) * 100)


def truncate_text(text: str, max_length: int = 200) -> str:
    """Tronca il testo a una lunghezza massima."""
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def clean_price_string(price_str: str) -> Optional[float]:
    """Converte una stringa di prezzo in float."""
    if not price_str:
        return None
    # Rimuove simboli valuta e spazi
    cleaned = re.sub(r'[^\d.,]', '', price_str)
    # Gestisce formato europeo (1.234,56 -> 1234.56)
    if ',' in cleaned and '.' in cleaned:
        # Formato 1.234,56
        if cleaned.rindex(',') > cleaned.rindex('.'):
            cleaned = cleaned.replace('.', '')
            cleaned = cleaned.replace(',', '.')
        # Formato 1,234.56 (già float)
        else:
            cleaned = cleaned.replace(',', '')
    elif ',' in cleaned:
        cleaned = cleaned.replace(',', '.')
    try:
        return float(cleaned)
    except ValueError:
        return None


def extract_asin_from_url(url: str) -> Optional[str]:
    """Estrae ASIN da un URL Amazon."""
    if not url:
        return None
    # Pattern: /dp/ASIN or /product/ASIN or /gp/product/ASIN
    patterns = [
        r'/dp/([A-Z0-9]{10})',
        r'/product/([A-Z0-9]{10})',
        r'/gp/product/([A-Z0-9]{10})',
        r'/exec/obidos/ASIN/([A-Z0-9]{10})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url, re.IGNORECASE)
        if match:
            return match.group(1)
    return None


def build_affiliate_url(product_url: str, associate_tag: str) -> str:
    """Aggiunge il tag affiliato all'URL Amazon."""
    if not associate_tag or not product_url:
        return product_url

    # Se l'URL ha già parametri, aggiunge &tag=
    if '?' in product_url:
        if 'tag=' not in product_url:
            return f"{product_url}&tag={associate_tag}"
    else:
        return f"{product_url}?tag={associate_tag}"

    return product_url


def get_category_emoji(category: str) -> str:
    """Restituisce l'emoji appropriata per la categoria."""
    emojis = {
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
        "music": "🎵",
        "gaming": "🎮",
        "phone": "📱",
        "camera": "📷",
        "tools": "🔧",
        "health": "💊",
        "baby": "🍼",
        "pet": "🐾",
        "automotive": "🚗",
        "office": "📎",
    }
    return emojis.get(category.lower(), "🛒")


def get_random_deal_intro() -> str:
    """Restituisce un'introduzione casuale per l'offerta."""
    intros = [
        "🔥 OFFERTA IMPERDIBILE!",
        "⚡ SUPER SCONTO!",
        "💥 PREZZO DA PAURA!",
        "🎯 AFFARE DEL GIORNO!",
        "⭐ OFFERTA TOP!",
        "🚀 VOLANO I PREZZI GIÙ!",
        "💰 RISPARMIO GARANTITO!",
        "🎉 NON FARTELO SFUGGIRE!",
        "🏆 SCONTO RECORD!",
        "📢 ATENZIONE, OFFERTA LIMITATA!",
    ]
    return random.choice(intros)


def is_good_deal(deal: Dict[str, Any], filters: Dict[str, Any]) -> bool:
    """Verifica se un'offerta soddisfa i filtri."""
    # Controllo prezzo minimo
    min_price = filters.get("min_price", 0)
    if deal.get("discounted_price", 0) < min_price:
        return False

    # Controllo prezzo massimo
    max_price = filters.get("max_price", float("inf"))
    if deal.get("discounted_price", 0) > max_price:
        return False

    # Controllo sconto minimo
    min_discount = filters.get("min_discount", 0)
    if deal.get("discount_percentage", 0) < min_discount:
        return False

    # Controllo sconto massimo (evita errori/offerte sospette)
    max_discount = filters.get("max_discount", 100)
    if deal.get("discount_percentage", 0) > max_discount:
        return False

    return True


def format_timestamp(dt: datetime = None) -> str:
    """Formatta timestamp in formato italiano."""
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%d/%m/%Y alle %H:%M")


def parse_schedule_time(time_str: str) -> tuple:
    """Converte 'HH:MM' in tupla (ore, minuti)."""
    parts = time_str.strip().split(":")
    return int(parts[0]), int(parts[1])


def should_post_now(schedule: Dict[str, List[str]]) -> bool:
    """Verifica se è ora di pubblicare secondo lo schedule."""
    now = datetime.now()
    current_time = now.strftime("%H:%M")

    day_name = now.strftime("%A").lower()
    # Mappa giorni inglesi -> italiano
    day_map = {
        "monday": "monday",
        "tuesday": "tuesday",
        "wednesday": "wednesday",
        "thursday": "thursday",
        "friday": "friday",
        "saturday": "saturday",
        "sunday": "sunday",
    }
    eng_day = day_map.get(day_name, day_name)

    if eng_day not in schedule:
        return False

    return current_time in schedule[eng_day]
