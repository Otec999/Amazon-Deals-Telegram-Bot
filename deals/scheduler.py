"""
⏰ Deal Scheduler - Pianificatore pubblicazione offerte
========================================================
Gestisce la pianificazione e l'esecuzione automatica
della pubblicazione delle offerte.
"""

import logging
import asyncio
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable, Any
from collections import defaultdict

logger = logging.getLogger(__name__)


class DealScheduler:
    """
    Pianificatore per la pubblicazione automatica delle offerte.
    Supporta schedule personalizzati per ogni giorno della settimana.
    """

    def __init__(
        self,
        schedule: Dict[str, List[str]] = None,
        default_interval: int = 180,  # minuti tra pubblicazioni in auto-mode
    ):
        """
        Inizializza il pianificatore.

        Args:
            schedule: Dict con giorni e orari di pubblicazione
                     Es: {"monday": ["09:00", "12:00", "15:00", "18:00", "21:00"]}
            default_interval: Intervallo predefinito tra pubblicazioni (minuti)
        """
        self.schedule = schedule or self._get_default_schedule()
        self.default_interval = default_interval
        self.is_running = False
        self.is_paused = False
        self._post_callbacks = []
        self._check_callbacks = []
        self._last_post_time = {}
        self._stats = {
            "total_scheduled": 0,
            "total_posted": 0,
            "total_failed": 0,
            "last_post": None,
        }

    @staticmethod
    def _get_default_schedule() -> Dict[str, List[str]]:
        """Schedule predefinita."""
        return {
            "monday":    ["09:00", "12:00", "15:00", "18:00", "21:00"],
            "tuesday":   ["09:00", "12:00", "15:00", "18:00", "21:00"],
            "wednesday": ["09:00", "12:00", "15:00", "18:00", "21:00"],
            "thursday":  ["09:00", "12:00", "15:00", "18:00", "21:00"],
            "friday":    ["09:00", "12:00", "15:00", "18:00", "21:00"],
            "saturday":  ["10:00", "14:00", "17:00", "20:00"],
            "sunday":    ["10:00", "14:00", "17:00", "20:00"],
        }

    def on_post(self, callback: Callable):
        """Registra callback per quando è ora di pubblicare."""
        self._post_callbacks.append(callback)

    def on_check(self, callback: Callable):
        """Registra callback per controllare nuove offerte."""
        self._check_callbacks.append(callback)

    async def run_scheduler(self):
        """
        Avvia il loop principale del pianificatore.
        Controlla ogni minuto se è ora di pubblicare.
        """
        self.is_running = True
        logger.info("🔄 Scheduler avviato")

        while self.is_running:
            try:
                now = datetime.now()

                if not self.is_paused:
                    # Controlla se è ora di pubblicare (controllo ogni minuto)
                    current_time_str = now.strftime("%H:%M")
                    day_name = now.strftime("%A").lower()

                    if day_name in self.schedule:
                        if current_time_str in self.schedule[day_name]:
                            # Evita pubblicazioni duplicate nello stesso minuto
                            last_key = f"{day_name}_{current_time_str}"
                            if last_key not in self._last_post_time or \
                               (datetime.now() - self._last_post_time[last_key]).total_seconds() > 60:

                                logger.info(f"⏰ Ora di pubblicare! {current_time_str}")
                                self._last_post_time[last_key] = datetime.now()
                                self._stats["total_scheduled"] += 1

                                # Esegui callback di pubblicazione
                                for callback in self._post_callbacks:
                                    try:
                                        result = await callback()
                                        if result:
                                            self._stats["total_posted"] += 1
                                            self._stats["last_post"] = datetime.now()
                                        else:
                                            self._stats["total_failed"] += 1
                                    except Exception as e:
                                        logger.error(f"Errore nel callback di pubblicazione: {e}")
                                        self._stats["total_failed"] += 1

                    # Controllo periodico nuove offerte (ogni ~30 minuti)
                    if now.minute % 30 == 0 and now.second < 10:
                        for callback in self._check_callbacks:
                            try:
                                await callback()
                            except Exception as e:
                                logger.error(f"Errore nel callback di controllo: {e}")

                # Attendi 30 secondi prima del prossimo controllo
                await asyncio.sleep(30)

            except asyncio.CancelledError:
                logger.info("⏹️ Scheduler cancellato")
                break
            except Exception as e:
                logger.error(f"Errore nel loop scheduler: {e}")
                await asyncio.sleep(60)  # Attendi di più in caso di errore

    async def stop(self):
        """Ferma lo scheduler."""
        self.is_running = False
        logger.info("⏹️ Scheduler fermato")

    def pause(self):
        """Mette in pausa le pubblicazioni."""
        self.is_paused = True
        logger.info("⏸️ Scheduler in pausa")

    def resume(self):
        """Riprende le pubblicazioni."""
        self.is_paused = False
        logger.info("▶️ Scheduler ripreso")

    def get_next_post_time(self) -> Optional[datetime]:
        """
        Calcola il prossimo orario di pubblicazione.
        """
        now = datetime.now()
        current_day = now.strftime("%A").lower()
        current_time = now.strftime("%H:%M")

        # Controlla gli orari di oggi dal più vicino
        if current_day in self.schedule:
            for time_str in self.schedule[current_day]:
                if time_str > current_time:
                    hours, minutes = map(int, time_str.split(":"))
                    next_time = now.replace(hour=hours, minute=minutes, second=0, microsecond=0)
                    if next_time > now:
                        return next_time

        # Cerca nei prossimi giorni
        for day_offset in range(1, 8):
            next_date = now + timedelta(days=day_offset)
            next_day = next_date.strftime("%A").lower()
            if next_day in self.schedule:
                first_time = self.schedule[next_day][0]
                hours, minutes = map(int, first_time.split(":"))
                next_time = next_date.replace(hour=hours, minute=minutes, second=0, microsecond=0)
                return next_time

        return None

    def get_stats(self) -> Dict[str, Any]:
        """Restituisce statistiche dello scheduler."""
        stats = dict(self._stats)
        stats["is_running"] = self.is_running
        stats["is_paused"] = self.is_paused
        stats["next_post"] = self.get_next_post_time()

        if stats.get("last_post"):
            stats["last_post"] = stats["last_post"].strftime("%H:%M:%S")
        if stats.get("next_post"):
            stats["next_post"] = stats["next_post"].strftime("%d/%m %H:%M")

        return stats

    def update_schedule(self, new_schedule: Dict[str, List[str]]):
        """Aggiorna lo schedule."""
        self.schedule = new_schedule
        logger.info("📅 Schedule aggiornato")
