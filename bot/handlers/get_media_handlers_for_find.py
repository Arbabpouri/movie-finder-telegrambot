import asyncio
from time import time
from sqlalchemy import select
from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from functions.filters_functions import filter_get_media_for_find
from settings.client import client
from settings.config import settings
from settings.strings import LARGE_SIZE, time_limit, LIMIT_FINISHED
from settings.database import get_db_session, UserModel
from workers.job_queue import get_queue


# region NewMessage Handlers

# NewMessage handler, get instagram url
@client.on(event=NewMessage(func=filter_get_media_for_find, incoming=True))
async def get_media_for_find(event: Message) -> None:
    
    try:
        
        size_mb = event.file.size / 1024 / 1024 # byte to Mb
        
        if size_mb > settings.DEFAULT_FILE_SIZE_MB:
            await event.reply(LARGE_SIZE)
            return
        
        async with get_db_session() as session:
            
            stmt = select(UserModel).where(UserModel.user_id == event.sender_id)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
            
            if not user:
                return
            
            limit = user.last_use - time()
            if limit > 0:
                limit_message = await event.reply(time_limit(limit=limit))
                await asyncio.sleep(limit)
                await limit_message.delete()
                await event.reply(LIMIT_FINISHED)
                return            
        
        q = await get_queue()
        await q.enqueue_job(
            'get_media_for_find_task',
            msg_id=event.id,
            sender_id=event.sender_id,
            chat_id=event.chat_id
        )   
            
    except Exception as e:
        print('error in get media for find handler', e)
    
    finally:
        raise StopPropagation
    

# endregion
