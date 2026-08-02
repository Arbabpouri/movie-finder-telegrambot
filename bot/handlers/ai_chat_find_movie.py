import asyncio
from time import time
from sqlalchemy import select
from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from functions.filters_functions import filter_user_move
from settings.client import client
from settings.strings import time_limit, LIMIT_FINISHED, TEXT_IS_LONG
from settings.database import get_db_session, UserModel
from settings.config import settings
from workers.job_queue import get_queue


# region NewMessage Handlers

# NewMessage handler, get instagram url
@client.on(event=NewMessage(pattern=r".*", func=filter_user_move, incoming=True))
async def ai_chat_find_movie(event: Message) -> None:
    
    try:
        
        text = str(event.message.message)
        
        if len(text) > settings.TEXT_MAX_LENGTH:
            await event.reply(TEXT_IS_LONG)
            return None
        
        async with get_db_session() as session:
            statement = select(UserModel).where(UserModel.user_id == int(event.sender_id))
            result = await session.execute(statement)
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
            'ai_chat_find_movie_task',
            text=text,
            sender_id=event.sender_id,
            chat_id=event.chat_id,
        )
            
    except Exception as e:
        print('error in ai chat find movie handler:', e)
    
    finally:
        raise StopPropagation
    

# endregion
