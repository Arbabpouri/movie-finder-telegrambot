# region imports

from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from functions.filters_functions import filter_get_media_for_find
from settings.client import client
from settings.config import DEFAULT_FILE_SIZE
from settings.strings import LARGE_SIZE, PLEASE_WAIT
from apis.movie_finder.find_movie import find_movie
import os

# endregion


# region NewMessage Handlers

# NewMessage handler, get instagram url
@client.on(event=NewMessage(func=filter_get_media_for_find))
async def get_media_for_find(event: Message) -> None:
    
    try:
        
        size_mb = event.file.size / 1024 / 1024
        
        msg = await event.reply(PLEASE_WAIT)
        if size_mb > DEFAULT_FILE_SIZE:
            await event.reply(LARGE_SIZE)
            return
        
        
        media = await client.download_media(event.message, file=r'download/video/')
        
        find = find_movie(media_dir=media)
        
        await event.reply(find)
            
    except Exception as e:
        print(e)
    
    finally:
        await msg.delete()
        if media:
            if os.path.exists(media):
                os.remove(media)
        raise StopPropagation
    

# endregion
