# region imports
import os
import asyncio
from time import time
from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from functions.filters_functions import filter_get_media_for_find
from functions.step_functions import Parts, set_step, delete_step
from functions.tools import clean_string
from settings.client import client
from settings.config import DEFAULT_FILE_SIZE, gemini_chat_prompt_movie_info
from settings.strings import LARGE_SIZE, PLEASE_WAIT, time_limit, LIMIT_FINISHED, finded_movie
from settings.database import SessionLocal, UserModel, MovieInfoModel
from apis.movie_finder.find_movie import find_movie
from apis.movie_finder.gemini import gemini_find_movie
from apis.movie_finder.movie_info import get_movie_info
from apis.ai_chat.gemini_chat import chat_gemini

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
            
            media = await client.download_media(event.message, file=r'download/video/')
            
            movie_name = await gemini_find_movie(file_path=media)
            find = None

            if movie_name:
                
                movie = session.query(MovieInfoModel).filter_by(name=clean_string(movie_name)).first()
                if movie:
                    await event.reply(
                        await finded_movie(
                            name=movie_name,
                            discription=movie.discription
                        )
                    )
                
                else:
                
                    movie_info = await chat_gemini(text=gemini_chat_prompt_movie_info(movie_name))
                    if movie_info:
                        movie_model = MovieInfoModel(name=clean_string(movie_name), discription=movie_info)
                        find = await finded_movie(name=movie_name, discription=movie_info)
                        session.add(movie_model)
                    else:
                        find = await get_movie_info(movie_name=movie_name)
            
            else:
                
                find = await find_movie(media_dir=media)
            
            await event.reply(find)
            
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
