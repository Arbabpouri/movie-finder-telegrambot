import asyncio
import os
import logging
from settings.database import default_data
from settings.config import settings
from handlers import *

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    client.start(bot_token=settings.BOT_TOKEN.get_secret_value())
    logger.info('Bot Run Successfully, Open Telegram and Start Chatting with Bot')
    client.run_until_disconnected()

def check_directory() -> None:
    os.makedirs(fr"./{settings.MEDIA_PATH.get_secret_value()}/movies", exist_ok=True)
    logger.info(f'Media directory created successfully, or already exists in {settings.MEDIA_PATH.get_secret_value()}')

if __name__ == '__main__':

    try:
        
        check_directory()
        loop = asyncio.get_event_loop()
        loop.run_until_complete(default_data())
        loop.run_until_complete(main())
        
    except Exception as e:
        print("Error in run bot :", e)
