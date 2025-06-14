# region imports

import os
import asyncio
from time import time
from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from functions.filters_functions import filter_get_media_for_find
from functions.step_functions import Parts, set_step, delete_step
from functions.find_algoritms import find_movie_with_media
from functions.speed_up_video import video_speed_up
from settings.client import client
from settings.config import DEFAULT_FILE_SIZE, MEDIA_PATH
from settings.strings import LARGE_SIZE, PLEASE_WAIT, time_limit, LIMIT_FINISHED, MOVIE_NOT_FOUND
from settings.database import SessionLocal, UserModel

# endregion


# region NewMessage Handlers

# NewMessage handler, get instagram url
@client.on(event=NewMessage(func=filter_get_media_for_find, incoming=True))
async def get_media_for_find(event: Message) -> None:
    
    try:
        
        set_step(event.sender_id, Parts.FIND_MOVIE)
        wait_msg = None
        size_mb = event.file.size / 1024 / 1024 # byte to Mb
        media = None
        find = None
        
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            if not user:
                return
            
            limit = user.last_use - time()
            if limit > 0:
                limit_message = await event.reply(time_limit(limit=limit))
                await asyncio.sleep(limit)
                await limit_message.delete()
                await event.reply(LIMIT_FINISHED)
                return
            
            wait_msg = await event.reply(PLEASE_WAIT)
            
            if size_mb > DEFAULT_FILE_SIZE:
                await event.reply(LARGE_SIZE)
                return
            
            media = await client.download_media(event.message, file=MEDIA_PATH)
            speed_up_media = await video_speed_up(video_in_path=media)
            if speed_up_media:
                find = await find_movie_with_media(media=speed_up_media)
            else:
                find = await find_movie_with_media(media=media)
                
            await event.reply(find if find else MOVIE_NOT_FOUND)
                
            
            user.last_use = time() + 10
            session.commit()
            
    except Exception as e:
        print(e)
    
    finally:
        delete_step(event.sender_id)
        if wait_msg: 
            await wait_msg.delete()
        if media:
            if os.path.exists(media):
                os.remove(media)
        raise StopPropagation
    

# endregion
