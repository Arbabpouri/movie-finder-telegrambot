import asyncio
from typing import Optional
from telethon import TelegramClient
from settings.config import settings


class CustomTelegramClient(TelegramClient):
    
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._bot_info = None
    
    @property
    def bot_info(self):
        
        if self._bot_info is None:
            loop = asyncio.get_event_loop()
            self._bot_info = loop.run_until_complete(self.get_me(input_peer=True))
        
        return self._bot_info
    
    def start(self, *args, **kwargs):
        
        client = super().start(*args, **kwargs)

        if client.is_connected():
            loop = asyncio.get_event_loop()
            self._bot_info = loop.run_until_complete(client.get_me(input_peer=True))

        return self


def get_client(session_name: Optional[str] = settings.SESSION_NAME.get_secret_value()) -> CustomTelegramClient:
        
    client = CustomTelegramClient(
        session=f"{settings.SESSION_PATH.get_secret_value()}/{session_name}",
        api_id=settings.API_ID,
        api_hash=settings.API_HASH.get_secret_value()
    )
    
    return client

client = get_client()
