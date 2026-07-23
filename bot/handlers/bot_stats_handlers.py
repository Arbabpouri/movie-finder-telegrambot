from sqlalchemy import select, func
from telethon.events import CallbackQuery, StopPropagation
from buttons.inline_buttons import InlineButtonsData
from settings.strings import bot_stats
from functions.filters_functions import filter_admin_move
from settings.client import client
from settings.database import get_db_session, UserModel, ChannelModel


# region CallbackQuery Handlers

# CallbackQuery handler, show bot stats
@client.on(event=CallbackQuery(data=InlineButtonsData.BOT_STATS, func=filter_admin_move))
async def bot_status(event: CallbackQuery.Event) -> None:
    
    try:
        
        async with get_db_session() as session:
   
            user_num_statement = select(func.count()).select_from(UserModel)
            channels_num_statement = select(func.count()).select_from(ChannelModel)
            
            user_num_result = await session.execute(user_num_statement)
            channels_num_result = await session.execute(channels_num_statement)
            
            users_num = user_num_result.scalar()
            channels_num = channels_num_result.scalar()
            
            await event.edit(bot_stats(users=users_num, channels=channels_num))
        
    finally:
        raise StopPropagation

# endregion
