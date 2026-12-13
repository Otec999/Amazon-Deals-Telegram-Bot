<img src="./assets/banner.svg" width="100%" alt="Amazon Deals">

[English](README.md) · [Русский](README_RU.md) · **Azərbaycan**

# 🛒 Amazon Deals Telegram Bot

Amazon təkliflərini avtomatik tapıb Telegram kanallarınızda dərc edən bot.

## İmkanlar

- 🔍 **Avtomatik təklif axtarışı** — Amazon Italy (amazon.it)
- 🇮🇹 **İtalyan məzmunu** — lokallaşdırılmış təsvirlər və tərtibat
- 📱 **Çoxkanallı dərc** — bir neçə Telegram kanalında dərc
- ⏰ **Cədvəl** — tənzimlənən dərc vaxtı
- 🏷️ **Filtrlər** — kateqoriya, qiymət və minimum endirim üzrə
- 📊 **Statistika** — təkliflərin nəticələrinin izlənməsi
- 🖼️ **Şəkillər** — məhsulun önbaxış şəkilləri
- 🔗 **Tərəfdaş keçidləri** — Amazon Associates dəstəyi

## Sürətli başlanğıc

```bash
git clone https://github.com/Otec999/Amazon-Deals-Telegram-Bot.git
cd Amazon-Deals-Telegram-Bot
pip install -r requirements.txt
cp config.example.py config.py
# Edit config.py with your settings
python bot.py
```

## Əmrlər

| Əmr | Təsvir |
|---------|-------------|
| `/start` | Botu işə salır |
| `/help` | Köməyi göstərir |
| `/status` | Botun statusu və statistikası |
| `/post_now` | Təklifi dərhal dərc edir |
| `/search <keyword>` | Təklif axtarır |
| `/pause` | Dərc etməni dayandırır |
| `/resume` | Dərc etməni davam etdirir |
| `/add_channel <ID>` | Kanal əlavə edir |
| `/remove_channel <ID>` | Kanalı silir |
| `/settings` | İnteraktiv tənzimləmələr |

## Tənzimləmə

1. Telegram-da [@BotFather](https://t.me/BotFather) vasitəsilə **bot tokeni alın**
2. **Botu** kanallarınıza administrator kimi əlavə edin
3. `config.py` faylını **tənzimləyin**:
   - `BOT_TOKEN` — Telegram bot tokeniniz
   - `CHANNEL_IDS` — dərc olunacaq kanalların ID-ləri
   - `AMAZON_ASSOCIATE_TAG` — Amazon tərəfdaş teqiniz (istəyə bağlı)
   - `CHECK_INTERVAL` — təkliflərin yoxlanma aralığı (dəqiqə)
   - Kateqoriya və qiymət filtrləri

## Layihənin quruluşu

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

## İş rejimləri

### Avtomatik rejim 🤖

Bot Amazon təkliflərini özü yoxlayır və onları tənzimlənmiş kanallarda dərc edir.

### Yarımavtomatik rejim 🔍

Bot təklifləri dərcdən əvvəl təsdiq üçün moderasiya kanalına göndərir.

### Əl rejimi ✋

Təklifləri əl ilə dərc etmək üçün `/post_now` və ya `/search` əmrlərindən istifadə edin.

## Lisenziya

MIT License

---

**👤 Müəllif: Otec999** | 📧 [GitHub](https://github.com/Otec999)
