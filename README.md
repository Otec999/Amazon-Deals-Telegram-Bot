<img src="./assets/banner.svg" width="100%" alt="Amazon Deals">

**English** · [Русский](README_RU.md) · [Azərbaycan](README_AZ.md)

# 🛒 Amazon Deals Telegram Bot

**🇮🇹 Italiano · 🇬🇧 English · 🇷🇺 Русский**

## 🇬🇧 English

A Telegram bot that automatically finds and publishes Amazon deals in your Telegram channels.

### Features
- 🔍 **Automatic deal search** from Amazon Italy (amazon.it)
- 🇮🇹 **Italian content** - localized descriptions and formatting
- 📱 **Multi-channel** - publish to multiple Telegram channels
- ⏰ **Scheduling** - configurable posting times
- 🏷️ **Filters** - by category, price, minimum discount
- 📊 **Statistics** - deal performance monitoring
- 🖼️ **Images** - product preview thumbnails
- 🔗 **Affiliate links** - Amazon Associates support

### Quick Start
```bash
git clone https://github.com/Otec999/Amazon-Deals-Telegram-Bot.git
cd Amazon-Deals-Telegram-Bot
pip install -r requirements.txt
cp config.example.py config.py
# Edit config.py with your settings
python bot.py
```

### Commands
| Command | Description |
|---------|-------------|
| `/start` | Start the bot |
| `/help` | Show help |
| `/status` | Bot status & statistics |
| `/post_now` | Publish a deal immediately |
| `/search <keyword>` | Search for deals |
| `/pause` | Pause publishing |
| `/resume` | Resume publishing |
| `/add_channel <ID>` | Add a channel |
| `/remove_channel <ID>` | Remove a channel |
| `/settings` | Interactive settings |

---

## 🇮🇹 Italiano

Un bot Telegram automatico per pubblicare offerte Amazon nei tuoi canali Telegram italiani.

### Caratteristiche
- 🔍 **Ricerca automatica** di offerte Amazon Italia
- 🇮🇹 **Contenuti localizzati** in italiano
- 📱 **Multi-canale** - pubblica in più canali
- ⏰ **Pianificazione** orari personalizzati
- 🏷️ **Filtri** per categoria, prezzo, sconto
- 📊 **Statistiche** di performance
- 🖼️ **Immagini** anteprime prodotto
- 🔗 **Link di affiliazione** Amazon

### Avvio Rapido
```bash
git clone https://github.com/Otec999/Amazon-Deals-Telegram-Bot.git
cd Amazon-Deals-Telegram-Bot
pip install -r requirements.txt
cp config.example.py config.py
# Modifica config.py con le tue impostazioni
python bot.py
```

### Comandi
| Comando | Descrizione |
|---------|-------------|
| `/start` | Avvia il bot |
| `/help` | Mostra aiuto |
| `/status` | Stato e statistiche |
| `/post_now` | Pubblica offerta ora |
| `/search <parola>` | Cerca offerte |
| `/pause` | Metti in pausa |
| `/resume` | Riprendi |
| `/add_channel <ID>` | Aggiungi canale |
| `/remove_channel <ID>` | Rimuovi canale |
| `/settings` | Impostazioni |

---

## 🇷🇺 Русский

Telegram бот для автоматической публикации предложений Amazon в итальянских каналах Telegram.

### Возможности
- 🔍 **Автоматический поиск** предложений Amazon Италия
- 🇮🇹 **Контент на итальянском** языке
- 📱 **Несколько каналов** - публикация в разные каналы
- ⏰ **Расписание** - настраиваемое время публикации
- 🏷️ **Фильтры** по категории, цене, скидке
- 📊 **Статистика** эффективности
- 🖼️ **Изображения** товаров
- 🔗 **Партнёрские ссылки** Amazon Associates

### Быстрый Старт
```bash
git clone https://github.com/Otec999/Amazon-Deals-Telegram-Bot.git
cd Amazon-Deals-Telegram-Bot
pip install -r requirements.txt
cp config.example.py config.py
# Отредактируйте config.py
python bot.py
```

### Команды
| Команда | Описание |
|---------|----------|
| `/start` | Запуск бота |
| `/help` | Помощь |
| `/status` | Статус и статистика |
| `/post_now` | Опубликовать сейчас |
| `/search <слово>` | Поиск предложений |
| `/pause` | Пауза |
| `/resume` | Продолжить |
| `/add_channel <ID>` | Добавить канал |
| `/remove_channel <ID>` | Удалить канал |
| `/settings` | Настройки |

---

## ⚙️ Configuration / Configurazione / Настройка

1. **Get a Bot Token** from [@BotFather](https://t.me/BotFather) on Telegram
2. **Add the bot** as administrator to your channels
3. **Configure** `config.py`:
   - `BOT_TOKEN` - Your Telegram bot token
   - `CHANNEL_IDS` - Channel IDs to publish in
   - `AMAZON_ASSOCIATE_TAG` - Your Amazon affiliate tag (optional)
   - `CHECK_INTERVAL` - Deal check interval (minutes)
   - Category and price filters

## 📁 Project Structure / Struttura / Структура

```
Amazon_Deals_Bot/
├── bot.py                 # 🚀 Main bot script
├── config.py              # ⚙️ Configuration
├── config.example.py      # 📋 Example config
├── requirements.txt       # 📦 Dependencies
├── run.bat                # 🪟 Windows launcher
├── run.sh                 # 🐧 Linux/Mac launcher
├── deals/                 # 📦 Deals module
│   ├── fetcher.py         # 🔍 Deal fetching
│   ├── formatter.py       # 📝 Message formatting
│   └── scheduler.py       # ⏰ Post scheduling
├── utils/                 # 🔧 Utilities
│   ├── database.py        # 🗄️ SQLite database
│   └── helpers.py         # Helper functions
├── data/                  # 💾 Persistent data
└── logs/                  # 📋 Log files
```

## 🔄 Operation Modes / Modalità / Режимы

### Auto Mode 🤖
Bot automatically checks Amazon deals and publishes them to configured channels.

### Semi-Auto Mode 🔍
Bot sends deals to a moderation channel for approval before publishing.

### Manual Mode ✋
Use `/post_now` or `/search` commands to manually publish deals.

## 🛡️ License / Licenza / Лицензия

MIT License

---

**👤 Author: Otec999** | 📧 [GitHub](https://github.com/Otec999)
