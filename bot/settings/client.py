import asyncio
from typing import Optional
from telethon import TelegramClient
from settings.config import settings


def get_client(session_name: Optional[str] = settings.SESSION_NAME.get_secret_value()) -> TelegramClient:
        
    client = TelegramClient(
        session=f"{settings.SESSION_PATH.get_secret_value()}/{session_name}",
        api_id=settings.API_ID,
        api_hash=settings.API_HASH.get_secret_value()
    )
    
    return client

client = get_client()
_bot_info = None

async def bot_info(bot_client: Optional[TelegramClient] = client):
    global _bot_info
    if _bot_info is None:
        _bot_info = await bot_client.get_me()
    return _bot_info
