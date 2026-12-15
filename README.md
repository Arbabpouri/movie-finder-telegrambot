🌐 **English** · [فارسی](README.fa.md)

# MovieFinder Telegram Bot

[![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Telethon](https://img.shields.io/badge/Telethon-1.44%2B-26A5E4?logo=telegram&logoColor=white)](https://docs.telethon.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis&logoColor=white)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

An asynchronous Persian-language Telegram bot built with **Telethon**, **Google Gemini**, **OpenAI**, **ARQ**, and **PostgreSQL** that identifies movies from Instagram Reels/posts, video clips, screenshots, and text descriptions.

## Features

- **Instagram Reel & Post Lookup**: Accepts `instagram.com` links, fetches media and captions via the One-API Instagram endpoint (`InstagramV1`), analyzes captions/hashtags or video content, and caches results in a Telegram media channel + PostgreSQL for instant repeat responses (with a re-check inline button).
- **Video & Photo Recognition**: Identifies movies directly from uploaded videos and photos using Google Gemini (`google-genai`). Videos between 9s and 90s are automatically sped up via `ffmpeg-python` before upload.
- **AI Plot & Text Search**: Understands short and long movie descriptions in chat using Gemini (with OpenAI fallback), supporting guess/probability responses, movie recommendations, and automated filtering for unsupported categories (Iranian/Turkish films, games, adult content, and download requests).
- **Movie Details & Download Buttons**: Retrieves and caches movie metadata in PostgreSQL (`MovieInfoModel`), queries TMDB (`TMDB_COOKIE_FILE_PATH`) or AI models for summaries, translates descriptions to Persian (`googletrans`), and attaches download link buttons via `DOWNLOAD_MOVIES_API_URL`.
- **Distributed Task Queue**: Offloads AI inference, Instagram downloads, and FFmpeg video processing to background `arq` workers backed by Redis.
- **User Access Controls**: Supports mandatory channel membership verification, per-user rate limiting (`last_use` cooldown), and referral tracking via `/start <user_id>`.
- **Admin Panel (`/admin`)**: Interactive inline panel for bot statistics, admin management, user ban/unban & lookup, forced-join channel management, and single-user or broadcast messaging.

## Tech Stack

- **Runtime & Packaging**: Python 3.13+, `uv`
- **Telegram Client**: `telethon`
- **AI & Translation**: `google-genai`, `openai`, `googletrans`
- **Database & Migrations**: PostgreSQL 16, SQLAlchemy (async), `asyncpg`, `alembic`
- **Task Queue & Cache**: Redis 7, `arq`
- **Media & Scraping**: `ffmpeg-python`, `aiohttp`, `httpx`, `beautifulsoup4`, `instaloader`, `orjson`, `pydantic-settings`
- **Containerization**: Docker, Docker Compose

## Project Structure

```text
movie-finder-telegrambot/
├── bot/
│   ├── alembic/                 # Database migrations & Alembic config
│   ├── apis/
│   │   ├── ai_chat/             # Gemini & OpenAI text chat clients
│   │   ├── downloaders/         # Instagram downloader integrations
│   │   ├── get_dl_url/          # External movie download URL checker
│   │   └── movie_finder/        # Gemini media analysis & TMDB/AI movie info
│   ├── buttons/                 # Bot commands, inline & URL keyboards
│   ├── cookies/                 # Cookie files (e.g. tmdb.json)
│   ├── functions/               # Movie-finding pipelines, FFmpeg speed-up, filters, steps
│   ├── handlers/                # Telethon event & callback handlers
│   ├── models/                  # SQLAlchemy models (User, Channel, Movie, MovieInfo)
│   ├── sessions/                # Telethon session files
│   ├── settings/                # Pydantic settings, DB setup, prompts, Persian strings
│   ├── workers/
│   │   ├── job_queue.py         # ARQ Redis connection pool factory
│   │   └── tasks/               # Background tasks (Instagram, AI chat, media)
│   ├── alembic.ini
│   ├── main.py                  # Bot entrypoint
│   └── worker.py                # ARQ worker entrypoint
├── .env.example                 # Environment variable template
├── Dockerfile                   # Multi-stage uv-based Python 3.13 image
├── docker-compose.yml           # Postgres, Redis, migrate, bot, and 2 ARQ workers
├── pyproject.toml
└── uv.lock
```

## Getting Started

### Prerequisites

- Python `>=3.13` and [`uv`](https://docs.astral.sh/uv/) (for local runs)
- FFmpeg installed on the system (for video speed-up)
- PostgreSQL 16 & Redis 7 (or Docker & Docker Compose)
- Telegram API credentials (`API_ID`, `API_HASH`) and a bot token from [@BotFather](https://t.me/BotFather)

### Option 1: Docker Compose (Recommended)

1. Clone the repository and create your `.env` file from the example:
   ```bash
   git clone https://github.com/Arbabpouri/movie-finder-telegrambot.git
   cd movie-finder-telegrambot
   cp .env.example .env
   ```
2. Fill in the required variables in `.env` (note that `docker-compose.yml` also expects `REDIS_PASSWORD` for the Redis container).
3. Build and start all services (`postgres`, `redis`, `migrate`, `bot`, `worker1`, `worker2`):
   ```bash
   docker compose up -d --build
   ```

### Option 2: Local Setup

1. Install dependencies with `uv`:
   ```bash
   uv sync --locked
   ```
2. Copy `.env.example` to `.env` and configure your local PostgreSQL, Redis, Telegram, and AI credentials.
3. Run database migrations from inside `bot/`:
   ```bash
   cd bot
   uv run alembic upgrade head
   ```
4. Start the bot and at least one ARQ worker (in separate terminals, inside `bot/`):
   ```bash
   uv run main.py
   ```
   ```bash
   WORKER_SESSION_NAME=worker_1 uv run worker.py
   ```

## Configuration

All configuration is loaded from `.env` via `pydantic-settings` in `bot/settings/config.py`. See `.env.example` for full examples and prompt placeholder requirements (`{text}` and `{movie_name}`).

| Group | Key Variables | Description |
| :--- | :--- | :--- |
| **Telegram Bot** | `SESSION_NAME`, `SESSION_PATH`, `API_ID`, `API_HASH`, `BOT_TOKEN` | Telethon client session and Telegram API/bot credentials |
| **Access & Storage** | `DEFAULT_ADMINS_USER_ID`, `CREATOR_USER_ID`, `DEFAULT_SUPPORT_CHANNEL_URL`, `MEDIA_CHANNEL`, `MEDIA_PATH`, `DEFAULT_FILE_SIZE_MB`, `TEXT_MAX_LENGTH` | Admin IDs, storage channel ID for cached media, file size/text limits |
| **Database & Cache** | `POSTGRESQL_DSN`, `REDIS_DSN`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `REDIS_PASSWORD` | PostgreSQL and Redis DSNs (`REDIS_PASSWORD` is used by `docker-compose.yml`) |
| **Instagram & Links** | `INSTAGRAMV1_API_KEY`, `INSTAGRAM_USERNAME`, `INSTAGRAM_PASSWORD`, `PROXYS`, `BAD_CAPTION_STARTS_WITH`, `DOWNLOAD_MOVIES_API_URL` | Instagram API/client credentials, proxy dict, caption filter, download URL endpoint |
| **OpenAI** | `OPENAI_API_KEY`, `OPENAI_MODEL`, `OPENAI_MODEL_CHEAP`, `OPENAI_NOT_FOUND`, `OPENAI_PROMPT_FIND_MOVIE`, `OPENAI_PROMPT_MOVIE_INFO` | OpenAI fallback model names and prompt templates |
| **Gemini** | `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_WORDS_LIMIT_NUM`, `GEMINI_NOT_FOUND`, `GEMINI_PROMPT_*` | Gemini model, word threshold, classification codes (`IR`, `TR`, `PH`, `GM`, `DR`, `THX`, `BF`, `FI`), and media/text prompts |
| **TMDB** | `TMDB_COOKIE_FILE_PATH` | Optional path to TMDB cookies `.json` file (e.g. `./cookies/tmdb.json`) |

## Usage

- **Bot Commands**:
  - `/start` — Displays the welcome menu and verifies forced-join channel membership (also supports `/start <referrer_id>`).
  - `/admin` — Opens the inline admin panel for authorized admins (stats, admin/user/channel management, broadcasts).
- **Finding Movies**:
  - Send an **Instagram post/reel link**, a **short video clip**, an **image/screenshot**, or a **text description** of the movie in private chat.
