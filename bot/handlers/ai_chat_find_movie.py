# region imports
import asyncio
from time import time
from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from telethon.tl.functions.messages import SetTypingRequest
from telethon.tl.types import SendMessageTypingAction
from functions.filters_functions import filter_user_move
from functions.step_functions import Parts, set_step, delete_step
from functions.tools import clean_string
from settings.client import client
from settings.strings import PLEASE_WAIT, time_limit, LIMIT_FINISHED, TEXT_IS_LONG, MOVIE_NOT_FOUND, finded_movie
from settings.database import SessionLocal, UserModel, MovieInfoModel
from settings.config import (
    TEXT_MAX_LENGTH,
    GPT_MODEL,
    gpt_prompt_movie_info,
    gemini_chat_prompt_movie_info,
    gpt_prompt_find_movie,
    gemini_chat_prompt_find_movie
)
from apis.ai_chat.gpt_chat import chat_chat_gpt
from apis.ai_chat.gemini_chat import chat_gemini
from apis.movie_finder.movie_info import get_movie_info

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
            
            find = await chat_gemini(gemini_chat_prompt_find_movie(text=text))
                        
            if not find:
                find = await chat_chat_gpt(gpt_prompt_find_movie(text=text), model=GPT_MODEL)
                if not find:
                    await event.reply(MOVIE_NOT_FOUND)
                    return
           
            movie = session.query(MovieInfoModel).filter_by(name=clean_string(find)).first()
            
            if movie:
                
                await event.reply(await finded_movie(
                        name=find,
                        year=movie.year,
                        discription=movie.discription,
                    )
                )
            
                return
            
            movie_info = await chat_gemini(text=gemini_chat_prompt_movie_info(movie_name=find))
            
            if not movie_info:
                movie_info = await chat_chat_gpt(text=gpt_prompt_movie_info(movie_name=find), model=GPT_MODEL)
            if not movie_info:
                movie_info = await get_movie_info(movie_name=find)
                session.commit()
                await event.reply(movie_info)
                return
            
            if movie_info:
                movie_model = MovieInfoModel(name=clean_string(find), discription=movie_info)
                session.add(movie_model)
                await event.reply(await finded_movie(name=find, discription=movie_info))
            else:
                await event.reply(MOVIE_NOT_FOUND)
            
            session.commit()
            
    except Exception as e:
        print(e)
    
    finally:
        delete_step(event.sender_id)
        if wait_msg: 
            await wait_msg.delete()
        raise StopPropagation
    

# endregion
