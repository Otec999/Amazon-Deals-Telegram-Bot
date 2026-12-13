<img src="./assets/banner.svg" width="100%" alt="Amazon Deals">

[English](README.md) · **Русский** · [Azərbaycan](README_AZ.md)

# 🛒 Amazon Deals Telegram Bot

Telegram-бот, который сам находит предложения Amazon и публикует их в ваших каналах Telegram.

## Возможности

- 🔍 **Автоматический поиск предложений** на Amazon Italy (amazon.it)
- 🇮🇹 **Итальянский контент** — локализованные описания и оформление
- 📱 **Несколько каналов** — публикация сразу в несколько каналов Telegram
- ⏰ **Расписание** — настраиваемое время публикации
- 🏷️ **Фильтры** — по категории, цене и минимальной скидке
- 📊 **Статистика** — наблюдение за результативностью предложений
- 🖼️ **Изображения** — превью товаров
- 🔗 **Партнёрские ссылки** — поддержка Amazon Associates

## Быстрый старт

```bash
git clone https://github.com/Otec999/Amazon-Deals-Telegram-Bot.git
cd Amazon-Deals-Telegram-Bot
pip install -r requirements.txt
cp config.example.py config.py
# Edit config.py with your settings
python bot.py
```

## Команды

| Команда | Описание |
|---------|-------------|
| `/start` | Запустить бота |
| `/help` | Показать справку |
| `/status` | Статус бота и статистика |
| `/post_now` | Сразу опубликовать предложение |
| `/search <keyword>` | Искать предложения |
| `/pause` | Приостановить публикацию |
| `/resume` | Возобновить публикацию |
| `/add_channel <ID>` | Добавить канал |
| `/remove_channel <ID>` | Удалить канал |
| `/settings` | Интерактивные настройки |

## Настройка

1. **Получите токен бота** у [@BotFather](https://t.me/BotFather) в Telegram
2. **Добавьте бота** администратором в свои каналы
3. **Настройте** `config.py`:
   - `BOT_TOKEN` — токен Telegram-бота
   - `CHANNEL_IDS` — ID каналов для публикации
   - `AMAZON_ASSOCIATE_TAG` — партнёрский тег Amazon (необязательно)
   - `CHECK_INTERVAL` — интервал проверки предложений (в минутах)
   - Фильтры по категории и цене

## Структура проекта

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

## Режимы работы

### Автоматический режим 🤖

Бот сам проверяет предложения Amazon и публикует их в настроенных каналах.

### Полуавтоматический режим 🔍

Бот отправляет предложения в канал модерации и публикует их после одобрения.

### Ручной режим ✋

Публикуйте предложения вручную командами `/post_now` или `/search`.

## Лицензия

MIT License

---

**👤 Автор: Otec999** | 📧 [GitHub](https://github.com/Otec999)
