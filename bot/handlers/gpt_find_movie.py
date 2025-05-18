# region imports
import asyncio
from time import time
from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from functions.filters_functions import filter_user_move
from functions.step_functions import Parts, set_step, delete_step
from settings.client import client
from settings.strings import PLEASE_WAIT, time_limit, LIMIT_FINISHED, TEXT_IS_LONG, MOVIE_NOT_FOUND
from settings.database import SessionLocal, UserModel
from settings.config import TEXT_MAX_LENGTH
from apis.gpt.gpt_text import chat_gpt_text

# endregion


# region NewMessage Handlers

# NewMessage handler, get instagram url
@client.on(event=NewMessage(pattern=r".*", func=filter_user_move))
async def gpt_find_movie(event: Message) -> None:
    
    try:
        
        set_step(event.sender_id, Parts.FIND_MOVIE_GPT)
        msg = await event.reply(PLEASE_WAIT)
        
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
            
            text = str(event.message.message)
            
            if len(text) > TEXT_MAX_LENGTH:
                await event.reply(TEXT_IS_LONG)
                return None
            
            
            find = await chat_gpt_text(text)
            
            await event.reply(find if find else MOVIE_NOT_FOUND)
            
            user.last_use = time() + 10
            session.commit()
            
    except Exception as e:
        print(e)
    
    finally:
        delete_step(event.sender_id)
        await msg.delete()
        raise StopPropagation
    

# endregion
