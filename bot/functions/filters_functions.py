from sqlalchemy import select
from telethon.types import MessageMediaPhoto, MessageMediaDocument
from models import UserModel
from settings.database import get_db_session
from functions.step_functions import get_user_step, Parts
from buttons.inline_buttons import InlineButtonsData


async def user_is_admin(user_id: int) -> bool:
    
    async with get_db_session() as session:
        statement = select(UserModel).where(UserModel.user_id == user_id, UserModel.is_admin == True)
        result = await session.execute(statement)
        user = result.scalar_one_or_none()
        return True if user else False
    
    
# region rules

async def filter_user_move(event) -> bool:
    return bool(
        event.is_private and
        not get_user_step(event.sender_id)
    )

async def filter_admin_move(event) -> bool:
    return bool(
        event.is_private and
        await user_is_admin(user_id=event.sender_id) and not get_user_step(event.sender_id)
    )

async def filter_add_admin(event) -> bool:
    user_step = get_user_step(event.sender_id)
    return bool(
        event.is_private and
        user_step and
        user_step.step == Parts.ADD_ADMIN and 
        await user_is_admin(event.sender_id)
    )
    
async def filter_del_admin(event) -> bool:
    user_step = get_user_step(event.sender_id)
    return bool(
        event.is_private and
        user_step and
        user_step.step == Parts.DELETE_ADMIN and 
        await user_is_admin(event.sender_id)
    )

async def filter_add_channel(event) -> bool:
    user_step = get_user_step(event.sender_id)
    return bool(
        event.is_private and
        user_step and
        user_step.step == Parts.ADD_CHANNEL and 
        await user_is_admin(event.sender_id)
    )  

async def filter_delete_channel(event) -> bool:
    return bool(
        event.is_private and
        str(event.data.decode()).startswith(InlineButtonsData.DELETE_CHANNEL.decode()) and 
        await filter_admin_move(event)
    )

async def filter_get_message_send_users(event) -> bool:
    user_step = get_user_step(event.sender_id)
    return bool(
        event.is_private and
        user_step and
        user_step.step == Parts.SEND_TO_USERS and 
        await user_is_admin(event.sender_id)
    )

async def filter_get_user_send(event) -> bool:
    user_step = get_user_step(event.sender_id)
    return bool(
        event.is_private and
        user_step and
        user_step.step == Parts.SEND_TO_USER and 
        await user_is_admin(event.sender_id)
    )
    
async def filter_get_message_send_user(event) -> bool:
    user_step = get_user_step(event.sender_id)
    return bool(
        event.is_private and
        user_step and
        user_step.step == Parts.GET_MESSAGE_SEND_TO_USER and 
        await user_is_admin(event.sender_id)
    )

async def filter_ban_user(event) -> bool:
    user_step = get_user_step(event.sender_id)
    return bool(
        event.is_private and
        user_step and
        user_step.step == Parts.BAN_USER and 
        await user_is_admin(event.sender_id)
    )

async def filter_unban_user(event) -> bool:
    user_step = get_user_step(event.sender_id)
    return bool(
        event.is_private and
        user_step and
        user_step.step == Parts.UNBAN_USER and 
        await user_is_admin(event.sender_id)
    )
    
async def filter_user_info(event) -> bool:
    user_step = get_user_step(event.sender_id)
    return bool(
        event.is_private and
        user_step and
        user_step.step == Parts.SHOW_USER_INFO and 
        await user_is_admin(event.sender_id)
    )

async def filter_get_media_for_find(event) -> bool:
    
    if event.is_private and isinstance(event.media, MessageMediaDocument) and event.media.video and await filter_user_move(event=event):
        return True
    
    return bool(
        event.is_private and
        isinstance(event.media, (MessageMediaPhoto)) and
        await filter_user_move(event=event)
    )

async def filter_check_movie(event) -> bool:
    
    return bool(
        event.is_private and
        str(event.data.decode()).startswith(InlineButtonsData.CHECK_MOVIE.decode()) and
        await filter_user_move(event)
    )

# endregion
