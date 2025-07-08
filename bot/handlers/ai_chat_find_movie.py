# region imports
import asyncio
from time import time
from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from telethon.tl.functions.messages import SetTypingRequest
from telethon.tl.types import SendMessageTypingAction
from functions.filters_functions import filter_user_move
from functions.step_functions import Parts, set_step, delete_step
from functions.find_algoritms import find_movie_with_about
from settings.client import client
from settings.strings import PLEASE_WAIT, time_limit, LIMIT_FINISHED, TEXT_IS_LONG, MOVIE_NOT_FOUND
from settings.database import SessionLocal, UserModel
from settings.config import TEXT_MAX_LENGTH, GEMINI_WORDS_LIMIT_NUM

# endregion


# region NewMessage Handlers

# NewMessage handler, get instagram url
@client.on(event=NewMessage(pattern=r".*", func=filter_user_move))
async def ai_chat_find_movie(event: Message) -> None:
    
    try:
        
        set_step(event.sender_id, Parts.FIND_MOVIE_GPT)
        wait_msg = None
        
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
            await client(SetTypingRequest(peer=event.chat_id, action=SendMessageTypingAction()))
            
            text = str(event.message.message)
            
            if len(text) > TEXT_MAX_LENGTH:
                await event.reply(TEXT_IS_LONG)
                return None
            
            user.last_use = time() + 10
            session.commit()
            
            find = await find_movie_with_about(text=text, words_more_limit=True if len(text.split(" ")) > GEMINI_WORDS_LIMIT_NUM else False)
            
            await event.reply(find.TEXT_RESPONSE if find.TEXT_RESPONSE else MOVIE_NOT_FOUND ,link_preview=False, parse_mode='markdown', buttons=find.BUTTONS)
            
    except Exception as e:
        print(e)
    
    finally:
        delete_step(event.sender_id)
        if wait_msg: 
            await wait_msg.delete()
        raise StopPropagation
    

# endregion
