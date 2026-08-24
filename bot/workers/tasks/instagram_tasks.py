import os
import logging
from telethon import TelegramClient
from time import time
from sqlalchemy import select
from telethon.types import PeerChannel, MessageMediaDocument
from buttons.inline_buttons import InlineButtons
from functions.step_functions import Parts, set_step, delete_step
from functions.find_algoritms import find_movie_with_media, find_movie_with_caption_hashtag, FindMovieResponse
from apis.downloaders.instagram import InstagramV1
from settings.strings import MEDIA_NOT_FOUND, PLEASE_WAIT, LARGE_SIZE
from settings.database import get_db_session
from models.movie_model import MovieModel, MovieInfoModel
from models.user_model import UserModel
from settings.config import settings

logger = logging.getLogger(__name__)

async def download_from_instagram_and_check_task(ctx, url: str, sender_id: int, chat_id: int) -> None:
    
    logger.info(f"[insta] START - sender: {sender_id}")
    
    try:
        
        set_step(sender_id, Parts.FIND_MOVIE_GPT)
        media = None
        wait_msg = None
        
        client: TelegramClient = ctx.get('client', None)
        if not client:
            logger.error("[insta] client is None")
            return
        
        wait_msg = await client.send_message(chat_id, PLEASE_WAIT)

        logger.info(f"[insta] Getting Instagram post: {url}")
        insta = InstagramV1(url=url)
        post = await insta.get_posts()
        
        if not post:
            logger.warning("[insta] No post found")
            await client.send_message(chat_id, MEDIA_NOT_FOUND)
            return
        
        caption = await insta.get_caption()
        movie_info = FindMovieResponse()
        if caption:
            logger.info(f"[insta] Caption found, searching...")
            movie_info = await find_movie_with_caption_hashtag(caption=caption)
        
        logger.info(f"[insta] Downloading media...")
        media = await insta.download_post()
        logger.info(f"[insta] Downloaded: {media if media else 'None'}")
        
        if not media and movie_info:
            logger.info(f"[insta] No media, sending text only")
            await client.send_message(chat_id, movie_info.TEXT_RESPONSE if movie_info.TEXT_RESPONSE else MEDIA_NOT_FOUND, buttons=movie_info.BUTTONS)
            
        else:
            
            if not movie_info or not movie_info.TEXT_RESPONSE:
                logger.info(f"[insta] Searching movie with media...")
                movie_info = await find_movie_with_media(media=media)
                if not movie_info.TEXT_RESPONSE:
                    movie_info.TEXT_RESPONSE = MEDIA_NOT_FOUND

            logger.info(f"[insta] Sending to channel...")
            msg_saved = await client.send_file(PeerChannel(settings.MEDIA_CHANNEL), file=media, caption=movie_info.TEXT_RESPONSE)
            logger.info(f"[insta] Saved to channel: {msg_saved.id}")
            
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
                if user:
                    user.last_use = time() + 10
                await session.commit()
            
            await client.send_message(
                chat_id, 
                msg_saved, 
                buttons=InlineButtons.check_movie(obj.id) if not movie_info.BUTTONS else (InlineButtons.check_movie(obj.id), movie_info.BUTTONS,)
            )
            logger.info(f"[insta] Response sent to user")
    
    except Exception as e:
        logger.error(f"[insta] ERROR: {e}")
        print("error in get instagram url worker : ", e)
    
    finally:
        delete_step(sender_id)
        if wait_msg:
            await wait_msg.delete()
        if media and os.path.exists(media):
            os.remove(media)
            logger.info(f"[insta] Media removed")
        logger.info(f"[insta] END - sender: {sender_id}")


async def check_agien_movie_task(ctx, sender_id: int, chat_id: int, msg_id: int, data: str) -> None:
    
    logger.info(f"[check] START - sender: {sender_id}, msg: {msg_id}")
    
    try:
        set_step(sender_id, Parts.FIND_MOVIE)
        
        client: TelegramClient = ctx.get('client', None)
        if not client:
            logger.error("[check] client is None")
            return
        
        media = None
        wait_msg = None
            
        wait_msg = await client.send_message(chat_id, PLEASE_WAIT)
            
        message = await client.get_messages(chat_id, ids=msg_id)
        logger.info(f"[check] Message found: {message.id if message else 'None'}")
        
        if message and message.file:
            size_mb = message.file.size / 1024 / 1024
            logger.info(f"[check] File size: {size_mb:.2f} MB")
            if size_mb > settings.DEFAULT_FILE_SIZE_MB:
                logger.warning(f"[check] File too large: {size_mb:.2f} MB > {settings.DEFAULT_FILE_SIZE_MB} MB")
                await client.send_message(chat_id, LARGE_SIZE)
                return
        
        async with get_db_session() as session:
                    
            stmt = select(UserModel).where(UserModel.user_id == sender_id)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
        
            if isinstance(message.media, MessageMediaDocument) and message.media.video:
                
                movie_id: str = data.split("_")[-1]
                movie_id = int(movie_id) if movie_id.isnumeric() else None
                logger.info(f"[check] Movie ID: {movie_id}")
                
                stmt = select(MovieModel).where(MovieModel.id == movie_id)
                result = await session.execute(stmt)
                movie = result.scalar_one_or_none()
                logger.info(f"[check] Movie found in DB: {movie is not None}")
                
                logger.info(f"[check] Downloading media...")
                media = await client.download_media(message.media, file=settings.MEDIA_PATH)
                logger.info(f"[check] Downloaded: {media if media else 'None'}")
                
                logger.info(f"[check] Searching movie with media...")
                find = await find_movie_with_media(media)
                logger.info(f"[check] Search result: {find.TEXT_RESPONSE is not None}")
                
                if find.TEXT_RESPONSE:
                    logger.info(f"[check] Sending to channel...")
                    msg_saved = await client.send_file(PeerChannel(settings.MEDIA_CHANNEL), message, caption=find.TEXT_RESPONSE)
                    logger.info(f"[check] Saved to channel: {msg_saved.id}")
                    
                    await client.send_message(
                        chat_id, 
                        msg_saved, 
                        buttons=InlineButtons.check_movie(msg_saved.id) if not find.BUTTONS else [InlineButtons.check_movie(msg_saved.id), find.BUTTONS]
                    )
                    if movie:
                        movie.msg_id = msg_saved.id
                        logger.info(f"[check] Movie updated with new msg_id")
                else:
                    logger.warning(f"[check] No response from search")
                    await client.send_message(chat_id, MEDIA_NOT_FOUND)
                
                if user:
                    user.last_use = time() + 10
                await session.commit()
                logger.info(f"[check] User updated")
            
    except Exception as e:
        logger.error(f"[check] ERROR: {e}")
        print("error in check movie agien task:", e)
    
    finally:
        delete_step(sender_id)
        if wait_msg: 
            await wait_msg.delete()
        if media and os.path.exists(media):
            os.remove(media)
            logger.info(f"[check] Media removed")
        logger.info(f"[check] END - sender: {sender_id}")