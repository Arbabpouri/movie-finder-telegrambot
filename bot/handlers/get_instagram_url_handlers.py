import asyncio
import os
from time import time
from sqlalchemy import select
from telethon.events import NewMessage, StopPropagation, CallbackQuery
from telethon.custom import Message
from telethon.types import PeerChannel, MessageMediaDocument
from buttons.inline_buttons import InlineButtons
from buttons.url_buttons import UrlButtons
from functions.filters_functions import filter_user_move, filter_check_movie
from functions.step_functions import Parts, set_step, delete_step
from functions.find_algoritms import find_movie_with_media, find_movie_with_caption_hashtag, FindMovieResponse
from apis.get_dl_url.scrap_dl_movie_api import check_dl_urls
from apis.downloaders.instagram import InstagramV1
from settings.client import client
from settings.strings import MEDIA_NOT_FOUND, PLEASE_WAIT, time_limit, LIMIT_FINISHED, LARGE_SIZE, OTHER_URL_ERROR
from settings.database import get_db_session, MovieModel, UserModel, MovieInfoModel
from settings.config import settings

# region NewMessage Handlers


# NewMessage handler, get instagram url
@client.on(event=NewMessage(incoming=True, pattern=r"https?:\/\/(?:www\.)?instagram\.com\.*", func=filter_user_move))
async def get_insta_url(event: Message) -> None:
    
    try:
        set_step(event.sender_id, Parts.FIND_MOVIE)
        url = str(event.message.message)
        media = None
        
        wait_msg = None
        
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
            
            wait_msg = await event.reply(PLEASE_WAIT)
            
            stmt = select(MovieModel).where(MovieModel.url == url)
            result = await session.execute(stmt)
            obj = result.scalar_one_or_none()
            
            if obj:
                
                get_msg = await client.get_messages(PeerChannel(settings.MEDIA_CHANNEL), ids=obj.msg_id)

                if get_msg:
                    
                    
                    buttons = [InlineButtons.check_movie(obj.id), ]
                    movie_name = obj.movie_info.name if obj.movie_info else None

                    if movie_name:

                        movie_download_urls = await check_dl_urls(movie_name=movie_name)
                    
                        if movie_download_urls:

                            buttons.append(UrlButtons.download_movie(movie_download_urls))
                        
                    await client.send_message(event.chat_id, get_msg, buttons=buttons)
                    return
                
                await session.delete(obj)
                await session.commit()
            
            insta = InstagramV1(url=url)
            post = await insta.get_posts()
            
            if not post:
                await event.reply(MEDIA_NOT_FOUND)
                return
            
            caption = await insta.get_caption()
            movie_info = FindMovieResponse()
            if caption:
                movie_info = await find_movie_with_caption_hashtag(caption=caption)
            
            media = await insta.download_post()
            
            if not media and movie_info:
                await event.reply(movie_info.TEXT_RESPONSE if movie_info.TEXT_RESPONSE else MEDIA_NOT_FOUND, buttons=movie_info.BUTTONS)
            else:
                
                if not movie_info or not movie_info.TEXT_RESPONSE:
                    movie_info = await find_movie_with_media(media=media)
                    if not movie_info.TEXT_RESPONSE:
                        movie_info.TEXT_RESPONSE = MEDIA_NOT_FOUND

                msg_saved = await client.send_file(PeerChannel(settings.MEDIA_CHANNEL), file=media, caption=movie_info.TEXT_RESPONSE)
                
                obj = MovieModel(url=url, msg_id=msg_saved.id)
                
                if movie_info.MOVIE_NAME:
                    
                    stmt = select(MovieInfoModel).where(MovieInfoModel.name == movie_info.MOVIE_NAME)
                    result = await session.execute(stmt)
                    info = result.scalar_one_or_none()

                    if info:

                        obj.movie_info = info
                
                await session.add(obj)
                
                user.last_use = time() + 10
                
                await session.commit()
                
                await client.send_message(
                    event.chat_id, 
                    msg_saved, 
                    buttons=InlineButtons.check_movie(obj.id) if not movie_info.BUTTONS else (InlineButtons.check_movie(obj.id), movie_info.BUTTONS,)
                )
    
    except Exception as e:
        print("error in get_insta_url handler : ", e)
    
    finally:
        delete_step(event.sender_id)
        if wait_msg:
            await wait_msg.delete()
        if media and os.path.exists(media):
            os.remove(media)
        raise StopPropagation


# NewMessage handler, get other url
@client.on(event=NewMessage(incoming=True, pattern=r"[(http(s)?):\/\/(www\.)?a-zA-Z0-9@:%._\+~#=]{2,256}\.[a-z]{2,6}\b([-a-zA-Z0-9@:%_\+.~#?&//=]*)", func=filter_user_move))
async def other_url(event: Message) -> None:
    
    try:
        
        await event.reply(OTHER_URL_ERROR)
        
    finally:
        raise StopPropagation


# endregion

# region CallBackQuery Handlers

# check bad media
@client.on(event=CallbackQuery(func=filter_check_movie))
async def check_agien_movie(event: CallbackQuery.Event) -> None:
    
    try:
        
        set_step(event.sender_id, Parts.FIND_MOVIE)
        
        media = None
        wait_msg = None
        
        async with get_db_session() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            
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
            
            wait_msg = await event.reply(PLEASE_WAIT)
            
            message = await event.get_message()
            
            size_mb = message.file.size / 1024 / 1024 # byte to Mb
            if size_mb > settings.DEFAULT_FILE_SIZE:
                await event.reply(LARGE_SIZE)
                return
            
            if isinstance(message.media, MessageMediaDocument) and message.media.video:
                
                movie_id: str = str(event.data.decode()).split("_")[-1]
                movie_id = int(movie_id) if movie_id.isnumeric() else None
                                
                stmt = select(MovieModel).where(MovieModel.id == movie_id)
                result = await session.execute(stmt)
                movie = result.scalar_one_or_none()
                
                media = await client.download_media(message.media, file=settings.MEDIA_PATH)
                
                find = await find_movie_with_media(media)
                
                if find.TEXT_RESPONSE:
                    msg_saved = await client.send_file(PeerChannel(settings.MEDIA_CHANNEL), message, caption=find.TEXT_RESPONSE)
                    await client.send_message(
                        event.chat_id, 
                        msg_saved, 
                        buttons=InlineButtons.check_movie(msg_saved.id) if not find.BUTTONS else [InlineButtons.check_movie(msg_saved.id), find.BUTTONS]
                    )
                    if movie:
                        movie.msg_id = msg_saved.id
                else:
                    await event.reply(MEDIA_NOT_FOUND)
                
                user.last_use = time() + 10
                await session.commit()
            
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
