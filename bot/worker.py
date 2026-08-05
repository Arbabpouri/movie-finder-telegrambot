import os
import logging
from telethon import TelegramClient
from arq import run_worker
from settings.client import get_client, bot_info
from settings.config import settings
from workers.job_queue import REDIS_SETTINGS
from workers.tasks.instagram_tasks import download_from_instagram_and_check_task, check_agien_movie_task
from workers.tasks.call_ai_tasks import ai_chat_find_movie_task, get_media_for_find_task

WORKER_SESSION_NAME = os.getenv('WORKER_SESSION_NAME', 'worker_1')

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

async def startup(ctx) -> None:
    logger.info("Worker is starting up...")
    client: TelegramClient = get_client(session_name=WORKER_SESSION_NAME)
    logger.info("Connecting to Telegram...")
    await client.connect()
    
    if not await client.is_user_authorized():
        logger.info("Bot not authorized, signing in with bot token...")
        await client.sign_in(bot_token=settings.BOT_TOKEN.get_secret_value())
    
    await bot_info(bot_client=client)  # Initialize bot_info with the connected client

    ctx['client'] = client
    logger.info("Connecting to Redis...")


async def shutdown(ctx) -> None:
    logger.info("Worker is shutting down...")
    client: TelegramClient = ctx.get("client")
    if client and client.is_connected():
        logger.info("Disconnecting from Telegram...")
        await client.disconnect()


class WorkerSettings:
    redis_settings = REDIS_SETTINGS
    functions = [
        download_from_instagram_and_check_task,
        check_agien_movie_task,
        ai_chat_find_movie_task,
        get_media_for_find_task,
    ]
    retry_jobs = True
    job_timeout = 500
    on_startup = startup
    on_shutdown = shutdown


def main() -> None:
    run_worker(WorkerSettings)

if __name__ == '__main__':
    main()
