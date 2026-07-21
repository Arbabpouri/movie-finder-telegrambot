import asyncio
from telethon import TelegramClient
from settings.config import settings


client = TelegramClient(
    session=f"{settings.SESSION_PATH.get_secret_value()}/{settings.SESSION_NAME.get_secret_value()}",
    api_id=settings.API_ID,
    api_hash=settings.API_HASH.get_secret_value()
).start(bot_token=settings.BOT_TOKEN.get_secret_value())

bot_info = asyncio.run(client.get_me())
