[English](README.md) · 🌐 **فارسی**

# ربات تلگرام فیلم‌یاب (MovieFinder)

[![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Telethon](https://img.shields.io/badge/Telethon-1.44%2B-26A5E4?logo=telegram&logoColor=white)](https://docs.telethon.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis&logoColor=white)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

یک ربات تلگرامی ناهمگام (Async) و فارسی‌زبان ساخته‌شده با **Telethon**، **Google Gemini**، **OpenAI**، **ARQ** و **PostgreSQL** برای شناسایی نام فیلم‌ها از طریق لینک ریلز/پست اینستاگرام، ویدیو، عکس و توصیف متنی.

## امکانات

- **جستجو از طریق ریلز و پست اینستاگرام**: دریافت لینک‌های `instagram.com`، واکشی رسانه و کپشن از طریق سرویس One-API (`InstagramV1`)، تحلیل کپشن/هشتگ‌ها یا محتوای ویدیو با هوش مصنوعی و ذخیره رسانه در کانال تلگرامی و دیتابیس PostgreSQL برای پاسخ‌دهی سریع در درخواست‌های تکراری (همراه با دکمه شیشه‌ای تست مجدد).
- **تشخیص فیلم از روی ویدیو و عکس**: تحلیل مستقیم ویدیوها و تصاویر ارسالی با استفاده از Google Gemini (`google-genai`). ویدیوهای بین ۹ تا ۹۰ ثانیه به‌طور خودکار پیش از ارسال به هوش مصنوعی با `ffmpeg-python` افزایش سرعت داده می‌شوند.
- **جستجو و پیشنهاد فیلم با توصیف متنی**: درک توصیف‌های کوتاه و بلند کاربر با کمک Gemini (و OpenAI به‌عنوان پشتیبان)، همراه با حالت حدس احتمالی، پیشنهاد فیلم و تشخیص خودکار موارد پشتیبانی‌نشده (فیلم‌های ایرانی/ترکی، بازی، محتوای نامناسب و درخواست دانلود).
- **اطلاعات فیلم و لینک دانلود**: کش کردن اطلاعات فیلم‌ها در PostgreSQL (`MovieInfoModel`)، دریافت توضیحات از TMDB (`TMDB_COOKIE_FILE_PATH`) یا مدل‌های هوش مصنوعی، ترجمه خودکار توضیحات به فارسی (`googletrans`) و افزودن دکمه لینک دانلود از طریق `DOWNLOAD_MOVIES_API_URL`.
- **صف پردازش توزیع‌شده**: انتقال پردازش‌های هوش مصنوعی، دانلود از اینستاگرام و تبدیل ویدیو با FFmpeg به ورکرهای پس‌زمینه `arq` بر بستر Redis.
- **مدیریت دسترسی و زیرمجموعه‌گیری**: بررسی عضویت اجباری در کانال‌ها، محدودیت زمانی بین درخواست‌ها (`last_use`) و ثبت دعوت کاربران از طریق `/start <user_id>`.
- **پنل مدیریت (`/admin`)**: پنل شیشه‌ای برای مشاهده آمار ربات، افزودن/حذف/مشاهده ادمین‌ها، مسدودسازی/رفع مسدودیت و مشاهده مشخصات کاربران، مدیریت کانال‌های قفل‌شده و ارسال پیام تکی یا همگانی.

## فناوری‌های استفاده‌شده

- **زبان و مدیریت پکیج**: Python 3.13+، `uv`
- **کلاینت تلگرام**: `telethon`
- **هوش مصنوعی و ترجمه**: `google-genai`، `openai`، `googletrans`
- **پایگاه داده و مایگریشن**: PostgreSQL 16، SQLAlchemy (Async)، `asyncpg`، `alembic`
- **صف کار و کش**: Redis 7، `arq`
- **رسانه و وب**: `ffmpeg-python`، `aiohttp`، `httpx`، `beautifulsoup4`، `instaloader`، `orjson`، `pydantic-settings`
- **کانتینرسازی**: Docker، Docker Compose

## ساختار پروژه

```text
movie-finder-telegrambot/
├── bot/
│   ├── alembic/                 # اسکریپت‌های مایگریشن و تنظیمات Alembic
│   ├── apis/
│   │   ├── ai_chat/             # کلاینت‌های چت متنی Gemini و OpenAI
│   │   ├── downloaders/         # ماژول‌های دانلود از اینستاگرام
│   │   ├── get_dl_url/          # بررسی‌کننده لینک دانلود فیلم
│   │   └── movie_finder/        # تحلیل رسانه با Gemini و دریافت اطلاعات فیلم از TMDB/AI
│   ├── buttons/                 # دستورات ربات، دکمه‌های شیشه‌ای و لینکی
│   ├── cookies/                 # فایل‌های کوکی (مانند tmdb.json)
│   ├── functions/               # الگوریتم‌های یافتن فیلم، افزایش سرعت ویدیو، فیلترها و مراحل
│   ├── handlers/                # هندلرهای پیام و کالبک Telethon
│   ├── models/                  # مدل‌های SQLAlchemy (User, Channel, Movie, MovieInfo)
│   ├── sessions/                # فایل‌های سشن Telethon
│   ├── settings/                # تنظیمات Pydantic، اتصال دیتابیس، پرامپت‌ها و متن‌های فارسی
│   ├── workers/
│   │   ├── job_queue.py         # اتصال به استخر Redis برای ARQ
│   │   └── tasks/               # تسک‌های پس‌زمینه (اینستاگرام، چت AI، رسانه)
│   ├── alembic.ini
│   ├── main.py                  # نقطه ورود اصلی ربات
│   └── worker.py                # نقطه ورود ورکر ARQ
├── .env.example                 # نمونه فایل متغیرهای محیطی
├── Dockerfile                   # ایمیج چندمرحله‌ای Python 3.13 با uv
├── docker-compose.yml           # سرویس‌های Postgres، Redis، migrate، bot و دو worker
├── pyproject.toml
└── uv.lock
```

## راه‌اندازی

### پیش‌نیازها

- Python `>=3.13` و ابزار [`uv`](https://docs.astral.sh/uv/) (برای اجرای محلی)
- نصب بودن `ffmpeg` روی سیستم (برای پردازش ویدیو)
- PostgreSQL 16 و Redis 7 (یا Docker و Docker Compose)
- اطلاعات API تلگرام (`API_ID`، `API_HASH`) و توکن ربات از [@BotFather](https://t.me/BotFather)

### روش اول: استفاده از Docker Compose (پیشنهادی)

۱. مخزن را کلون کنید و فایل `.env` را از روی نمونه بسازید:
```bash
git clone https://github.com/Arbabpouri/movie-finder-telegrambot.git
cd movie-finder-telegrambot
cp .env.example .env
```
۲. مقادیر مورد نیاز را در `.env` تکمیل کنید (توجه داشته باشید که `docker-compose.yml` برای کانتینر Redis از متغیر `REDIS_PASSWORD` نیز استفاده می‌کند).
۳. تمام سرویس‌ها (`postgres`، `redis`، `migrate`، `bot`، `worker1` و `worker2`) را بیلد و اجرا کنید:
```bash
docker compose up -d --build
```

### روش دوم: اجرای محلی

۱. وابستگی‌ها را با `uv` نصب کنید:
```bash
uv sync --locked
```
۲. فایل `.env.example` را به `.env` کپی کرده و اطلاعات PostgreSQL، Redis، تلگرام و سرویس‌های هوش مصنوعی را وارد کنید.
۳. مایگریشن‌های دیتابیس را از داخل پوشه `bot/` اجرا کنید:
```bash
cd bot
uv run alembic upgrade head
```
۴. ربات و حداقل یک ورکر ARQ را (در دو ترمینال جداگانه و از داخل پوشه `bot/`) اجرا کنید:
```bash
uv run main.py
```
```bash
WORKER_SESSION_NAME=worker_1 uv run worker.py
```

## پیکربندی

تمام تنظیمات از طریق `pydantic-settings` در `bot/settings/config.py` از فایل `.env` خوانده می‌شوند. برای مشاهده نمونه‌ها و فرمت placeholderهای الزامی در پرامپت‌ها (`{text}` و `{movie_name}`) فایل `.env.example` را بررسی کنید.

| بخش | متغیرهای اصلی | توضیحات |
| :--- | :--- | :--- |
| **ربات تلگرام** | `SESSION_NAME`, `SESSION_PATH`, `API_ID`, `API_HASH`, `BOT_TOKEN` | نام و مسیر سشن Telethon و مشخصات API / توکن ربات |
| **دسترسی و ذخیره‌سازی** | `DEFAULT_ADMINS_USER_ID`, `CREATOR_USER_ID`, `DEFAULT_SUPPORT_CHANNEL_URL`, `MEDIA_CHANNEL`, `MEDIA_PATH`, `DEFAULT_FILE_SIZE_MB`, `TEXT_MAX_LENGTH` | آیدی ادمین‌ها، کانال ذخیره رسانه، محدودیت حجم فایل و طول متن |
| **دیتابیس و کش** | `POSTGRESQL_DSN`, `REDIS_DSN`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `REDIS_PASSWORD` | رشته اتصال PostgreSQL و Redis (متغیر `REDIS_PASSWORD` در `docker-compose.yml` استفاده می‌شود) |
| **اینستاگرام و لینک دانلود** | `INSTAGRAMV1_API_KEY`, `INSTAGRAM_USERNAME`, `INSTAGRAM_PASSWORD`, `PROXYS`, `BAD_CAPTION_STARTS_WITH`, `DOWNLOAD_MOVIES_API_URL` | کلید API/حساب اینستاگرام، پروکسی، فیلتر کپشن و آدرس سرویس دریافت لینک دانلود |
| **OpenAI** | `OPENAI_API_KEY`, `OPENAI_MODEL`, `OPENAI_MODEL_CHEAP`, `OPENAI_NOT_FOUND`, `OPENAI_PROMPT_FIND_MOVIE`, `OPENAI_PROMPT_MOVIE_INFO` | مدل‌های پشتیبان OpenAI و قالب پرامپت‌ها |
| **Gemini** | `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_WORDS_LIMIT_NUM`, `GEMINI_NOT_FOUND`, `GEMINI_PROMPT_*` | مدل Gemini، آستانه تعداد کلمات، کدهای دسته‌بندی (`IR`, `TR`, `PH`, `GM`, `DR`, `THX`, `BF`, `FI`) و پرامپت‌ها |
| **TMDB** | `TMDB_COOKIE_FILE_PATH` | مسیر اختیاری فایل `.json` کوکی‌های TMDB (مثلاً `./cookies/tmdb.json`) |

## نحوه استفاده

- **دستورات ربات**:
  - `/start` — نمایش منوی شروع و بررسی عضویت اجباری در کانال‌ها (پشتیبانی از لینک دعوت `/start <referrer_id>`).
  - `/admin` — باز کردن پنل شیشه‌ای مدیریت برای ادمین‌های مجاز.
- **یافتن فیلم**:
  - کافی است در چت خصوصی ربات یک **لینک پست/ریلز اینستاگرام**، **ویدیوی کوتاه**، **عکس/اسکرین‌شات** یا **توضیح متنی** از فیلم ارسال کنید.
