import os
from time import time
from sqlalchemy import select
from telethon.types import PeerChannel, MessageMediaDocument
from buttons.inline_buttons import InlineButtons
from functions.step_functions import Parts, set_step, delete_step
from functions.find_algoritms import find_movie_with_media, find_movie_with_caption_hashtag, FindMovieResponse
from apis.downloaders.instagram import InstagramV1
from settings.client import CustomTelegramClient
from settings.strings import MEDIA_NOT_FOUND, PLEASE_WAIT, LARGE_SIZE
from settings.database import get_db_session
from models.movie_model import MovieModel, MovieInfoModel
from models.user_model import UserModel
from settings.config import settings


async def download_from_instagram_and_check_task(ctx, url: str, sender_id: int, chat_id: int) -> None:
    
    try:
        
        set_step(sender_id, Parts.FIND_MOVIE_GPT)
        
        client: CustomTelegramClient = ctx.get('client', None)
        if not client:
            return
        
        wait_msg = await client.send_message(chat_id, PLEASE_WAIT)

        insta = InstagramV1(url=url)
        post = await insta.get_posts()
        
        if not post:
            await client.send_message(chat_id, MEDIA_NOT_FOUND)
            return
        
        caption = await insta.get_caption()
        movie_info = FindMovieResponse()
        if caption:
            movie_info = await find_movie_with_caption_hashtag(caption=caption)
        
        media = await insta.download_post()
        
        if not media and movie_info:
            await client.send_message(chat_id, movie_info.TEXT_RESPONSE if movie_info.TEXT_RESPONSE else MEDIA_NOT_FOUND, buttons=movie_info.BUTTONS)
            
        else:
            
            if not movie_info or not movie_info.TEXT_RESPONSE:
                movie_info = await find_movie_with_media(media=media)
                if not movie_info.TEXT_RESPONSE:
                    movie_info.TEXT_RESPONSE = MEDIA_NOT_FOUND

            msg_saved = await client.send_file(PeerChannel(settings.MEDIA_CHANNEL), file=media, caption=movie_info.TEXT_RESPONSE)
            
            obj = MovieModel(url=url, msg_id=msg_saved.id)
            
            async with get_db_session() as session:
                
                stmt = select(UserModel).where(UserModel.user_id == sender_id)
                result = await session.execute(stmt)
                user = result.scalar_one_or_none()
            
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
                chat_id, 
                msg_saved, 
                buttons=InlineButtons.check_movie(obj.id) if not movie_info.BUTTONS else (InlineButtons.check_movie(obj.id), movie_info.BUTTONS,)
            )
    
    except Exception as e:
        print("error in get instagram url worker : ", e)
    
    finally:
        delete_step(sender_id)
        if wait_msg:
            await wait_msg.delete()
        if media and os.path.exists(media):
            os.remove(media)


async def check_agien_movie_task(ctx, sender_id: int, chat_id: int, msg_id: int, data: str) -> None:
    
    try:
        set_step(sender_id, Parts.FIND_MOVIE)
        
        client: CustomTelegramClient = ctx.get('client', None)
        if not client:
            return
        
        media = None
        wait_msg = None
            
        wait_msg = await client.send_message(chat_id, PLEASE_WAIT)
            
        message = await client.get_messages(chat_id, ids=msg_id)
        
        size_mb = message.file.size / 1024 / 1024 # byte to Mb
        if size_mb > settings.DEFAULT_FILE_SIZE_MB:
            await client.send_message(chat_id, LARGE_SIZE)
            return
        
        
        async with get_db_session() as session:
                    
            stmt = select(UserModel).where(UserModel.user_id == sender_id)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
        
            if isinstance(message.media, MessageMediaDocument) and message.media.video:
                
                movie_id: str = data.split("_")[-1]
                movie_id = int(movie_id) if movie_id.isnumeric() else None
                                
                stmt = select(MovieModel).where(MovieModel.id == movie_id)
                result = await session.execute(stmt)
                movie = result.scalar_one_or_none()
                
                media = await client.download_media(message.media, file=settings.MEDIA_PATH)
                
                find = await find_movie_with_media(media)
                
                if find.TEXT_RESPONSE:
                    msg_saved = await client.send_file(PeerChannel(settings.MEDIA_CHANNEL), message, caption=find.TEXT_RESPONSE)
                    await client.send_message(
                        chat_id, 
                        msg_saved, 
                        buttons=InlineButtons.check_movie(msg_saved.id) if not find.BUTTONS else [InlineButtons.check_movie(msg_saved.id), find.BUTTONS]
                    )
                    if movie:
                        movie.msg_id = msg_saved.id
                else:
                    await client.send_message(chat_id, MEDIA_NOT_FOUND)
                
                user.last_use = time() + 10
                await session.commit()
            
    except Exception as e:
        print("error in check movie agien task:", e)
    
    finally:
        delete_step(sender_id)
        if wait_msg: 
            await wait_msg.delete()
        if media:
            if os.path.exists(media):
                os.remove(media)
