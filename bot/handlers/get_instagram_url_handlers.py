# region imports

import asyncio
import os
from time import time
from telethon.events import NewMessage, StopPropagation, CallbackQuery
from telethon.custom import Message
from telethon.types import PeerChannel, MessageMediaDocument
from buttons.inline_buttons import InlineButtons
from functions.filters_functions import filter_user_move
from functions.step_functions import Parts, set_step, delete_step
from functions.tools import clean_string
from settings.client import client
from settings.strings import MEDIA_NOT_FOUND, PLEASE_WAIT, time_limit, LIMIT_FINISHED, LARGE_SIZE, finded_movie
from settings.database import SessionLocal, MovieModel, UserModel, MovieInfoModel
from settings.config import MEDIA_CHANNEL, DEFAULT_FILE_SIZE, gemini_chat_prompt_movie_info
from apis.downloaders.instagram import instagram_client
from apis.movie_finder.find_movie import find_movie
from apis.movie_finder.gemini import gemini_find_movie
from apis.ai_chat.gemini_chat import chat_gemini
from apis.movie_finder.movie_info import get_movie_info

# endregion


# region NewMessage Handlers


# NewMessage handler, get instagram url
@client.on(event=NewMessage(pattern=r"https?:\/\/(?:www\.)?instagram\.com\.*", func=filter_user_move, incoming=True))
async def get_insta_url(event: Message) -> None:
    
    try:
        set_step(event.sender_id, Parts.FIND_MOVIE)
        url = str(event.message.message)
        media = None
        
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
            
            obj = session.query(MovieModel).filter_by(url=url).first()
            
            if obj:
                
                get_msg = await client.get_messages(PeerChannel(MEDIA_CHANNEL), ids=obj.msg_id)
                if get_msg:
                    await client.send_message(event.chat_id, get_msg, buttons=InlineButtons.check_movie(obj.id))
                    return
                
                session.delete(obj)
                session.commit()
                        
            media = await instagram_client(url)
            
            if not media.MEDIAS:
                await event.reply(MEDIA_NOT_FOUND)
                return
            media = media.MEDIAS[0]
            
            movie_name = await gemini_find_movie(file_path=media)
            find = None
            
            if movie_name:
                
                movie = session.query(MovieInfoModel).filter_by(name=clean_string(movie_name)).first()
                if movie:
                    find = await finded_movie(name=movie_name, discription=movie.discription)
                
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
            
            msg_saved = await client.send_file(PeerChannel(MEDIA_CHANNEL), file=media, caption=find)
            obj = MovieModel(url=url, msg_id=msg_saved.id)
            session.add(obj)
            user.last_use = time() + 10
            session.commit()
            await client.send_message(event.chat_id, msg_saved, buttons=InlineButtons.check_movie(obj.id))

            session.add(obj)
            session.commit()
    
    except Exception as e:
        print("error in get_insta_url", e)
    
    finally:
        delete_step(event.sender_id)
        if wait_msg:
            await wait_msg.delete()
        if media and os.path.exists(media):
            os.remove(media)
        raise StopPropagation
    

# endregion

# region CallBackQuery Handlers

# check bad media
@client.on(event=CallbackQuery(func=filter_user_move))
async def check_agien_movie(event: CallbackQuery.Event) -> None:
    
    try:
        
        set_step(event.sender_id, Parts.FIND_MOVIE)
        
        media = None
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
            
            message = await event.get_message()
            
            size_mb = message.file.size / 1024 / 1024 # byte to Mb
            if size_mb > DEFAULT_FILE_SIZE:
                await event.reply(LARGE_SIZE)
                return
            
            if isinstance(message.media, MessageMediaDocument) and message.media.video:
                await event.answer(PLEASE_WAIT, alert=True)
                
                movie_id = int(str(event.data.decode()).split("_")[-1])
                
                movie = session.query(MovieModel).filter_by(id=movie_id).first()
                media = await client.download_media(message.media, file=r'download/video/')
                
                movie_name = await gemini_find_movie(file_path=media)                
                find = None
                movie = None
                
                if movie_name:
                    movie = session.query(MovieInfoModel).filter_by(name=clean_string(movie_name)).first()
                    if movie:
                        find = await finded_movie(name=movie_name, discription=movie.discription)
                    else:
                        movie_info = await chat_gemini(text=gemini_chat_prompt_movie_info(movie_name))
                        if movie_info:
                            find = await finded_movie(name=movie_name, discription=movie_info)
                            movie = MovieInfoModel(name=clean_string(movie_name), discription=movie_info)
                            session.add(movie)
                        else:
                            find = await get_movie_info(movie_name=movie_name)
                else:
                    find = await find_movie(media_dir=media)
                
                if find:
                    msg_saved = await client.send_file(PeerChannel(MEDIA_CHANNEL), message, caption=find)
                    await client.send_message(event.chat_id, msg_saved, buttons=InlineButtons.check_movie(msg_saved.id))
                    if movie:
                        movie.msg_id = msg_saved.id
                else:
                    await event.reply(MEDIA_NOT_FOUND)
                
                user.last_use = time() + 10
                session.commit()
            
    except Exception as e:
        print("error in check_agien_movie", e)
    
    finally:
        delete_step(event.sender_id)
        if wait_msg: 
            await wait_msg.delete()
        if media:
            if os.path.exists(media):
                os.remove(media)
        raise StopPropagation


# endregion