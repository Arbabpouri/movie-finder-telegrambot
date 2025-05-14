# region imports

from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from buttons.text_buttons import TextButtons, TextButtonsString
from functions.filters_functions import filter_get_media_for_find
from settings.client import client
from settings.database import SessionLocal, UserModel, ConfigsModel
from apis.downloaders.instagram import InstagramInstantdpSite

# endregion


# region NewMessage Handlers

# NewMessage handler, get instagram url
@client.on(event=NewMessage(func=filter_get_media_for_find))
async def get_media_for_find(event: Message) -> None:
    
    try:
        
        pass
    
    finally:
        raise StopPropagation
    

# endregion
