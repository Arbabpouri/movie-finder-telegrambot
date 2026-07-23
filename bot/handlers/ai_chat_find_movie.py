import asyncio
from time import time
from sqlalchemy import select
from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from telethon.tl.functions.messages import SetTypingRequest
from telethon.tl.types import SendMessageTypingAction
from functions.filters_functions import filter_user_move
from functions.step_functions import Parts, set_step, delete_step
from functions.find_algoritms import find_movie_with_about
from settings.client import client
from settings.strings import PLEASE_WAIT, time_limit, LIMIT_FINISHED, TEXT_IS_LONG, MOVIE_NOT_FOUND
from settings.database import get_db_session, UserModel
from settings.config import settings


# region NewMessage Handlers

# NewMessage handler, get instagram url
@client.on(event=NewMessage(pattern=r".*", func=filter_user_move))
async def ai_chat_find_movie(event: Message) -> None:
    
    try:
        
        set_step(event.sender_id, Parts.FIND_MOVIE_GPT)
        wait_msg = None
        
        async with get_db_session() as session:
            statement = select(UserModel).where(UserModel.user_id == event.sender_id)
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
            
            wait_msg = await event.reply(PLEASE_WAIT)
            await client(SetTypingRequest(peer=event.chat_id, action=SendMessageTypingAction()))
            
            text = str(event.message.message)
            
            if len(text) > settings.TEXT_MAX_LENGTH:
                await event.reply(TEXT_IS_LONG)
                return None
            
            user.last_use = time() + 10
            await session.commit()
            
            find = await find_movie_with_about(text=text, words_more_limit=True if len(text.split(" ")) > settings.GEMINI_WORDS_LIMIT_NUM else False)
            
            await event.reply(find.TEXT_RESPONSE if find.TEXT_RESPONSE else MOVIE_NOT_FOUND ,link_preview=False, parse_mode='markdown', buttons=find.BUTTONS)
            
    except Exception as e:
        print(e)
    
    finally:
        delete_step(event.sender_id)
        if wait_msg: 
            await wait_msg.delete()
        raise StopPropagation
    

# endregion
