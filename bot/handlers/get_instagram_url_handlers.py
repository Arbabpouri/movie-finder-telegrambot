import asyncio
import os
from time import time
from sqlalchemy import select
from telethon.events import NewMessage, StopPropagation, CallbackQuery
from telethon.custom import Message
from telethon.types import PeerChannel
from buttons.inline_buttons import InlineButtons
from buttons.url_buttons import UrlButtons
from functions.filters_functions import filter_user_move, filter_check_movie
from functions.step_functions import Parts, set_step, delete_step
from apis.get_dl_url.scrap_dl_movie_api import check_dl_urls
from settings.client import client
from settings.strings import time_limit, LIMIT_FINISHED, OTHER_URL_ERROR
from settings.database import get_db_session, MovieModel, UserModel
from settings.config import settings
from workers.job_queue import get_queue


# region NewMessage Handlers


# NewMessage handler, get instagram url
@client.on(event=NewMessage(incoming=True, pattern=r"https?:\/\/(?:www\.)?instagram\.com\.*", func=filter_user_move))
async def get_insta_url(event: Message) -> None:
    
    try:

        url = str(event.message.message)
        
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

            q = await get_queue()
            await q.enqueue_job(
                'download_from_instagram_and_check_task',
                url=url,
                sender_id=event.sender_id,
                chat_id=event.chat_id,
            )
    
    except Exception as e:
        print("error in get_insta_url handler : ", e)
    
    finally:        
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
            'check_agien_movie_task',
            sender_id=event.sender_id,
            chat_id=event.chat_id,
            msg_id=event.id,
            data=event.data.decode()
        )
            
    except Exception as e:
        print("error in check_agien_movie", e)
    
    finally:
        raise StopPropagation


# endregion
