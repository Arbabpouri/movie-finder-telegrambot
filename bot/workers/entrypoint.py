import os
from arq import run_worker
from workers.queue import REDIS_SETTINGS
from settings.client import get_client, CustomTelegramClient
from workers.tasks.instagram_tasks import download_from_instagram_and_check_task, check_agien_movie_task
from workers.tasks.call_ai_tasks import ai_chat_find_movie_task, get_media_for_find_task

WORKER_SESSION_NAME = os.getenv('WORKER_SESSION_NAME', 'worker_1')


async def startup(ctx) -> None:
    client: CustomTelegramClient = get_client(session_name=WORKER_SESSION_NAME)
    ctx['client'] = client


async def shutdown(ctx) -> None:
    client: CustomTelegramClient = ctx.get("client")
    if client and client.is_connected():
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
