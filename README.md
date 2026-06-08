# 🛒 Amazon Deals Telegram Bot (Offerte Amazon)

Un bot Telegram automatico per pubblicare offerte Amazon nei tuoi canali Telegram italiani.

## 📋 Caratteristiche

- 🔍 **Ricerca automatica** di offerte Amazon tramite API
- 🇮🇹 **Contenuti in italiano** - descrizioni e formattazione localizzate
- 📱 **Multi-canale** - pubblica in più canali Telegram contemporaneamente
- ⏰ **Pianificazione** - programma gli orari di pubblicazione
- 🏷️ **Filtri** - per categoria, prezzo, sconto minimo
- 📊 **Statistiche** - monitoraggio delle performance dei deal
- 🖼️ **Immagini** - inclusione di anteprime dei prodotti
- 🔗 **Link di affiliazione** - supporto per Amazon Affiliate

## 🚀 Installazione

```bash
# Clona il repository
git clone <your-repo-url>
cd Amazon_Deals_Bot

# Installa le dipendenze
pip install -r requirements.txt

# Configura il bot
cp config.example.py config.py
# Modifica config.py con i tuoi token e ID canali

# Avvia il bot
python bot.py
```

## ⚙️ Configurazione

1. **Ottieni un Token Bot** da [@BotFather](https://t.me/BotFather) su Telegram
2. **Aggiungi il bot** come amministratore dei tuoi canali
3. **Configura** i parametri in `config.py`:
   - `BOT_TOKEN` - Token del tuo bot Telegram
   - `CHANNEL_IDS` - ID dei canali dove pubblicare
   - `AMAZON_ASSOCIATE_TAG` - Il tuo tag affiliato Amazon (opzionale)
   - `CHECK_INTERVAL` - Intervallo di controllo nuove offerte (minuti)
   - Categorie e filtri dei prezzi

## 🔧 Comandi

| Comando | Descrizione |
|---------|-------------|
| `/start` | Avvia il bot |
| `/help` | Mostra aiuto |
| `/status` | Stato del bot e statistiche |
| `/post_now` | Pubblica un'offerta immediatamente |
| `/add_channel <ID>` | Aggiungi un canale |
| `/remove_channel <ID>` | Rimuovi un canale |
| `/pause` | Metti in pausa la pubblicazione |
| `/resume` | Riprendi la pubblicazione |
| `/categories` | Mostra le categorie disponibili |
| `/next_deal` | Mostra la prossima offerta programmata |

## 📁 Struttura del Progetto

```
Amazon_Deals_Bot/
├── bot.py                 # Main bot script
├── config.py              # Configurazione
├── requirements.txt       # Dipendenze
├── deals/                 # Modulo offerte
│   ├── __init__.py
│   ├── fetcher.py         # Recupero offerte
│   ├── formatter.py       # Formattazione messaggi
│   └── scheduler.py       # Pianificazione
├── utils/                 # Utility
│   ├── __init__.py
│   ├── database.py        # Database SQLite
│   └── helpers.py         # Funzioni di supporto
├── data/                  # Dati persistenti
│   └── deals.db           # Database SQLite
└── logs/                  # Log files
    └── bot.log
```

## 🔄 Modalità di Funzionamento

### Auto Mode
Il bot controlla automaticamente le offerte Amazon a intervalli regolari e le pubblica nei canali configurati.

### Semi-Auto Mode
Il bot trova le offerte e le invia a un canale di moderazione; tu approvi o rifiuti manualmente prima della pubblicazione.

### Manual Mode
Usa `/post_now` per pubblicare un'offerta specifica o da una categoria.

## 🛡️ Licenza

MIT License
