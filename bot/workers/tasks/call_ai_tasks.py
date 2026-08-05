import os
from time import time
from sqlalchemy import select
from telethon.tl.functions.messages import SetTypingRequest
from telethon.tl.types import SendMessageTypingAction
from functions.step_functions import Parts, set_step, delete_step
from functions.find_algoritms import find_movie_with_about, find_movie_with_media
from settings.client import CustomTelegramClient
from settings.strings import PLEASE_WAIT, MOVIE_NOT_FOUND
from settings.database import get_db_session
from models.user_model import UserModel
from settings.config import settings


async def ai_chat_find_movie_task(ctx, text: str, sender_id: int, chat_id: int) -> None:
    
    try:
        
        client: CustomTelegramClient = ctx.get('client', None)
        wait_msg = await client.send_message(chat_id, PLEASE_WAIT)
        if not client:
            return
        
        set_step(sender_id, Parts.FIND_MOVIE_GPT)
        
        await client(SetTypingRequest(peer=chat_id, action=SendMessageTypingAction()))
        
        async with get_db_session() as session:
            statement = select(UserModel).where(UserModel.user_id == sender_id)
            result = await session.execute(statement)
            user = result.scalar_one_or_none()
            
            user.last_use = time() + 10
            await session.commit()

            find = await find_movie_with_about(text=text, words_more_limit=True if len(text.split(" ")) > settings.GEMINI_WORDS_LIMIT_NUM else False)
            
            await client.send_message(
                chat_id, 
                find.TEXT_RESPONSE if find.TEXT_RESPONSE else MOVIE_NOT_FOUND,
                link_preview=False, 
                parse_mode='markdown', 
                buttons=find.BUTTONS
            )
            
            
    except Exception as e:
        print('error in ai chat find movie task:', e)
    
    finally:
        delete_step(sender_id)
        if wait_msg: 
            await wait_msg.delete()


async def get_media_for_find_task(ctx, msg_id: int, sender_id: int, chat_id: int) -> None:
    
    try:
        
        client: CustomTelegramClient = ctx.get('client', None)
        if not client:
            return

        wait_msg = await client.send_message(chat_id, PLEASE_WAIT, reply_to=msg_id)

        set_step(sender_id, Parts.FIND_MOVIE)
        media = None
        find = None
        
        message = await client.get_messages(chat_id, ids=msg_id)
        media = await client.download_media(message, file=settings.MEDIA_PATH.get_secret_value())
        find = await find_movie_with_media(media=media)
        
        async with get_db_session() as session:
            
            stmt = select(UserModel).where(UserModel.user_id == sender_id)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
                    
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
        
        
    except Exception as e:
        print('error in get media for find task', e)
    
    finally:
        delete_step(sender_id)
        if wait_msg: 
            await wait_msg.delete()
        if media:
            if os.path.exists(media):
                os.remove(media) 
