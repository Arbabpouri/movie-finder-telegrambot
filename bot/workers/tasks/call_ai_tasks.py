import os
import logging
from telethon import TelegramClient
from time import time
from sqlalchemy import select
from telethon.tl.functions.messages import SetTypingRequest
from telethon.tl.types import SendMessageTypingAction
from functions.step_functions import Parts, set_step, delete_step
from functions.find_algoritms import find_movie_with_about, find_movie_with_media
from settings.strings import PLEASE_WAIT, MOVIE_NOT_FOUND
from settings.database import get_db_session
from models.user_model import UserModel
from settings.config import settings

logger = logging.getLogger(__name__)

async def ai_chat_find_movie_task(ctx, text: str, sender_id: int, chat_id: int) -> None:
    
    logger.info(f"[ai_chat] START - sender: {sender_id}")
    
    try:
        
        client: TelegramClient = ctx.get('client', None)
        if not client:
            logger.error("[ai_chat] client is None")
            return
        
        wait_msg = await client.send_message(chat_id, PLEASE_WAIT)
        set_step(sender_id, Parts.FIND_MOVIE_GPT)
        await client(SetTypingRequest(peer=chat_id, action=SendMessageTypingAction()))
        
        async with get_db_session() as session:
            statement = select(UserModel).where(UserModel.user_id == sender_id)
            result = await session.execute(statement)
            user = result.scalar_one_or_none()
            
            if user:
                user.last_use = time() + 10
                await session.commit()

            logger.info(f"[ai_chat] Searching movie...")
            find = await find_movie_with_about(text=text, words_more_limit=True if len(text.split(" ")) > settings.GEMINI_WORDS_LIMIT_NUM else False)
            logger.info(f"[ai_chat] Movie search completed. Response: {find.TEXT_RESPONSE[:30] if find.TEXT_RESPONSE else 'No response'}")
            
            await client.send_message(
                chat_id, 
                find.TEXT_RESPONSE if find.TEXT_RESPONSE else MOVIE_NOT_FOUND,
                link_preview=False, 
                parse_mode='markdown', 
                buttons=find.BUTTONS
            )
            logger.info(f"[ai_chat] Response sent")
            
    except Exception as e:
        logger.error(f"[ai_chat] ERROR: {e}")
        print('error in ai chat find movie task:', e)
    
    finally:
        delete_step(sender_id)
        if wait_msg: 
            await wait_msg.delete()
        logger.info(f"[ai_chat] END - sender: {sender_id}")


async def get_media_for_find_task(ctx, msg_id: int, sender_id: int, chat_id: int) -> None:
    
    logger.info(f"[media_task] START - msg: {msg_id}, sender: {sender_id}")
    
    try:
        
        client: TelegramClient = ctx.get('client', None)
        if not client:
            logger.error("[media_task] client is None")
            return

        wait_msg = await client.send_message(chat_id, PLEASE_WAIT, reply_to=msg_id)
        set_step(sender_id, Parts.FIND_MOVIE)
        
        media = None
        find = None
        
        message = await client.get_messages(chat_id, ids=msg_id)
        logger.info(f"[media_task] Message found: {message.id if message else 'None'}")
        
        media_path = settings.MEDIA_PATH.get_secret_value()
        logger.info(f"[media_task] Downloading to: {media_path}")
        media = await client.download_media(message, file=media_path)
        logger.info(f"[media_task] Downloaded: {media if media else 'None'}")
        
        if media:
            logger.info(f"[media_task] File size: {os.path.getsize(media)} bytes")
        
        find = await find_movie_with_media(media=media)
        
        async with get_db_session() as session:
            stmt = select(UserModel).where(UserModel.user_id == sender_id)
            user = await session.scalar(stmt)
            if user:
                user.last_use = time() + 10
                await session.commit()
        
        await client.send_message(
            chat_id,
            find.TEXT_RESPONSE if find.TEXT_RESPONSE else MOVIE_NOT_FOUND,
            link_preview=False, 
            parse_mode='markdown', 
            buttons=find.BUTTONS,
            reply_to=msg_id
        )
        logger.info(f"[media_task] Response sent")
        
    except Exception as e:
        logger.error(f"[media_task] ERROR: {e}")
        print('error in get media for find task', e)
    
    finally:
        delete_step(sender_id)
        if wait_msg: 
            await wait_msg.delete()
        if media and os.path.exists(media):
            os.remove(media)
            logger.info(f"[media_task] Media removed")
        logger.info(f"[media_task] END - msg: {msg_id}")
