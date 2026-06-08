"""
📝 Deal Message Formatter - Formatta messaggi per Telegram
============================================================
Converte i dati delle offerte in messaggi Telegram ben formattati.
"""

import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from utils.helpers import (
    format_price,
    get_category_emoji,
    truncate_text,
)

logger = logging.getLogger(__name__)


class DealFormatter:
    """
    Formatta le offerte Amazon per la pubblicazione su Telegram.
    Supporta diversi template e stili di formattazione.
    """

    def __init__(self, template: str = None, category_emojis: Dict[str, str] = None):
        self.default_template = template or self._get_default_template()
        self.category_emojis = category_emojis or {}

    @staticmethod
    def _get_default_template() -> str:
        """Template predefinito per i messaggi."""
        return """{intro}

{emoji} **{title}**

💰 ~~€{original_price:.2f}~~ **€{discounted_price:.2f}** (-{discount_percentage}%)
⭐ {rating}/5 ({reviews_count} recensioni)

{description}

🔗 [🛒 Acquista su Amazon]({affiliate_url})"""

    @staticmethod
    def _get_compact_template() -> str:
        """Template compatto per i messaggi."""
        return """{emoji} **{title}**

💰 ~~€{original_price:.2f}~~ → **€{discounted_price:.2f}** 🔥 -{discount_percentage}%
⭐ {rating}

{description}

🔗 [Compra ora]({affiliate_url})"""

    @staticmethod
    def _get_flash_deal_template() -> str:
        """Template per offerte lampo."""
        return """⚡ **OFFERTA LAMPO** ⚡

{emoji} **{title}**

💰 ~~€{original_price:.2f}~~ → **€{discounted_price:.2f}**
📉 Risparmi: **€{savings:.2f}** (-{discount_percentage}%)

{description}

🕐 Offerta a tempo limitato!
🔗 [🏃 CORSAA! ACQUISTA ORA]({affiliate_url})"""

    def format_deal_message(
        self,
        deal: Dict[str, Any],
        template: str = "default",
        include_intro: bool = True,
        max_description_length: int = 150,
    ) -> str:
        """
        Formatta un'offerta in messaggio Telegram.

        Args:
            deal: Dizionario con i dati dell'offerta
            template: Tipo di template ('default', 'compact', 'flash')
            include_intro: Se includere l'introduzione
            max_description_length: Lunghezza massima descrizione

        Returns:
            Messaggio formattato per Telegram
        """
        if not deal:
            return ""

        # Seleziona template
        if template == "compact":
            tmpl = self._get_compact_template()
        elif template == "flash":
            tmpl = self._get_flash_deal_template()
        else:
            tmpl = self.default_template

        # Prepara variabili
        title = deal.get("title", "Prodotto Amazon")
        # Escape per Markdown
        title = self._escape_markdown(title)

        category = deal.get("category", "")
        emoji = self._get_emoji(category)

        original_price = deal.get("original_price", 0)
        discounted_price = deal.get("discounted_price", 0)
        discount_percentage = deal.get("discount_percentage", 0)
        savings = (original_price - discounted_price) if original_price and discounted_price else 0

        rating = deal.get("rating", 0)
        reviews_count = deal.get("reviews_count", 0)

        # Descrizione
        description = self._generate_description(deal)
        description = self._escape_markdown(description)
        description = truncate_text(description, max_description_length)

        affiliate_url = deal.get("affiliate_url", deal.get("product_url", "#"))

        # Intro casuale
        intro = self._get_random_intro() if include_intro else ""

        # Formatta il messaggio
        message = tmpl.format(
            intro=intro,
            emoji=emoji,
            title=title,
            original_price=original_price or 0,
            discounted_price=discounted_price or 0,
            discount_percentage=discount_percentage or 0,
            savings=savings,
            rating=rating or "N/D",
            reviews_count=reviews_count or 0,
            description=description,
            affiliate_url=affiliate_url,
        )

        # Pulisci righe vuote multiple
        import re
        message = re.sub(r'\n{3,}', '\n\n', message)

        return message.strip()

    def format_deal_preview(
        self,
        deal: Dict[str, Any],
        index: int = 1,
        total: int = 1,
    ) -> str:
        """
        Formatta una preview dell'offerta (per moderazione).
        """
        title = deal.get("title", "Sconosciuto")
        asin = deal.get("asin", "N/D")
        original_price = deal.get("original_price", 0)
        discounted_price = deal.get("discounted_price", 0)
        discount = deal.get("discount_percentage", 0)

        preview = (
            f"📋 **Offerta #{index}/{total}**\n\n"
            f"**{title}**\n"
            f"ASIN: `{asin}`\n"
            f"💰 ~~€{original_price:.2f}~~ → **€{discounted_price:.2f}**\n"
            f"📉 Sconto: **-{discount}%**\n\n"
            f"⭐ Valutazione: {deal.get('rating', 'N/D')}/5\n"
            f"📝 Recensioni: {deal.get('reviews_count', 'N/D')}\n"
        )

        if deal.get("clicks_estimate"):
            preview += f"👆 Click stimati: {deal.get('clicks_estimate')}\n"

        preview += "\n_Usa i pulsanti per approvare o saltare._"

        return preview

    def format_status_message(self, stats: Dict[str, Any]) -> str:
        """
        Formatta il messaggio di stato del bot.
        """
        status = (
            "📊 **STATISTICHE BOT OFFERTE AMAZON**\n\n"
            f"📦 Offerte totali: **{stats.get('total_deals', 0)}**\n"
            f"📅 Offerte oggi: **{stats.get('today_deals', 0)}**\n"
            f"⏳ In attesa: **{stats.get('pending_deals', 0)}**\n"
            f"📉 Sconto medio: **{stats.get('avg_discount', 0):.1f}%**\n"
            f"📤 Post oggi: **{stats.get('today_posts', 0)}**\n"
            f"📢 Canali attivi: **{stats.get('active_channels', 0)}**\n"
        )

        top_cat = stats.get("top_category")
        if top_cat:
            emoji = self._get_emoji(top_cat.get("category", ""))
            status += f"🏆 Categoria top: {emoji} {top_cat.get('category', 'N/D')} ({top_cat.get('cnt', 0)} offerte)\n"

        status += f"\n🕐 Ultimo aggiornamento: {datetime.now().strftime('%H:%M:%S')}"
        return status

    def format_help_message(self) -> str:
        """
        Formatta il messaggio di aiuto.
        """
        help_text = (
            "🤖 **Bot Offerte Amazon - Aiuto**\n\n"
            "Questo bot cerca e pubblica automaticamente le migliori "
            "offerte Amazon nei tuoi canali Telegram.\n\n"
            "**Comandi disponibili:**\n\n"
            "`/start` - Avvia il bot\n"
            "`/help` - Mostra questo messaggio\n"
            "`/status` - Statistiche e stato del bot\n"
            "`/post_now` - Pubblica un'offerta immediatamente\n"
            "`/pause` - Metti in pausa le pubblicazioni\n"
            "`/resume` - Riprendi le pubblicazioni\n"
            "`/add_channel <ID>` - Aggiungi un canale\n"
            "`/remove_channel <ID>` - Rimuovi un canale\n"
            "`/categories` - Mostra le categorie disponibili\n"
            "`/search <keyword>` - Cerca offerte per parola chiave\n"
            "`/settings` - Impostazioni del bot\n\n"
            "**Modalità operative:**\n"
            "• **Auto**: Pubblicazione automatica nei canali\n"
            "• **Semi-auto**: Le offerte vanno approvate prima\n"
            "• **Manuale**: Solo comandi manuali\n\n"
            "_Per configurare, modifica il file config.py_"
        )
        return help_text

    def _generate_description(self, deal: Dict[str, Any]) -> str:
        """Genera una descrizione per l'offerta."""
        desc = deal.get("description", "")

        if desc:
            return desc

        # Genera descrizione automatica
        category = deal.get("category", "")
        discount = deal.get("discount_percentage", 0)

        descriptions = {
            "electronics": "Prodotto di elettronica di alta qualità",
            "computers": "Prodotto informatico a prezzo scontato",
            "home": "Articolo per la casa in offerta",
            "sports": "Attrezzatura sportiva scontata",
            "books": "Libro in offerta speciale",
            "toys": "Gioco o giocattolo a prezzo ridotto",
            "fashion": "Capo di moda in sconto",
            "beauty": "Prodotto di bellezza in offerta",
            "garden": "Prodotto per giardino e fai da te",
            "food": "Prodotto alimentare in offerta",
        }

        base_desc = descriptions.get(category.lower(), "Prodotto Amazom in offerta speciale")
        return f"{base_desc} con sconto del {discount}%!"

    def _get_emoji(self, category: str) -> str:
        """Restituisce l'emoji per la categoria."""
        if category in self.category_emojis:
            return self.category_emojis[category]
        return get_category_emoji(category)

    def _get_random_intro(self) -> str:
        """Restituisce un'introduzione casuale."""
        import random
        intros = [
            "🔥 **OFFERTA IMPERDIBILE!**",
            "⚡ **SUPER SCONTO!**",
            "💥 **PREZZO DA PAURA!**",
            "🎯 **AFFARE DEL GIORNO!**",
            "⭐ **OFFERTA TOP!**",
            "🚀 **VOLANO I PREZZI GIÙ!**",
            "💰 **RISPARMIO GARANTITO!**",
            "🎉 **NON FARTELO SFUGGIRE!**",
            "🏆 **SCONTO RECORD!**",
            "📢 **ATENZIONE, OFFERTA LIMITATA!**",
        ]
        return random.choice(intros)

    @staticmethod
    def _escape_markdown(text: str) -> str:
        """
        Escape dei caratteri speciali Markdown per Telegram.
        """
        if not text:
            return ""

        # Caratteri da escapare
        special_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']

        for char in special_chars:
            text = text.replace(char, f'\\{char}')

        return text
