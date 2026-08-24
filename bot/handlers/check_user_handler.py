from telethon.events import NewMessage, CallbackQuery, StopPropagation
from telethon.custom import Message
from telethon.types import MessageMediaPhoto, MessageMediaWebPage
from buttons.inline_buttons import InlineButtonsData
from buttons.commands import Commands
from settings.strings import START_MENU, MEDIA_SENDED_NOT_SUPPORT
from settings.client import client
from functions.check_user import check_user
from functions.step_functions import delete_step


# CallbackQuery handler, show send message panel
@client.on(event=CallbackQuery(func=lambda e: e.is_private))
async def check_user_inline(event: CallbackQuery.Event) -> None:
    
    try:

        invited_by = None
        data = str(event.data.decode())

        if data.startswith(InlineButtonsData.JOINED_IN_CHANNEL.decode()):
            
            await event.delete()
            invited_by = data.split("_")[-1]
            invited_by = int(invited_by) if invited_by.isnumeric() else None
        
        if not await check_user(event.sender_id, invited_by):
            raise StopPropagation
        
        if data.startswith(InlineButtonsData.JOINED_IN_CHANNEL.decode()):
            await client.send_message(event.chat, START_MENU, link_preview=False)
            raise StopPropagation
    
    except Exception as e:
        print(e)
            

# NewMessage handler, show send message panel
@client.on(event=NewMessage(func=lambda e: e.is_private, incoming=True))
async def check_user_text(event: Message) -> None:
    
    try:

        if (
            event.media and
            not (
                hasattr(event.media, 'video') or 
                isinstance(event.media, MessageMediaPhoto) or
                isinstance(event.media, MessageMediaWebPage)
            )
        ):

            await event.reply(MEDIA_SENDED_NOT_SUPPORT)
            raise StopPropagation
            
        invited_by = None
        text = str(event.message.message)
        if text.startswith(f"{Commands.START} "):
            
            await event.delete()
            invited_by = text.split(" ")[-1]
            invited_by = int(invited_by) if invited_by.isnumeric() else None

        if not await check_user(event.sender_id, invited_by):
            raise StopPropagation
        
        if text.startswith(Commands.START):
            await client.send_message(event.chat_id, START_MENU, link_preview=False)
            delete_step(event.sender_id)
            raise StopPropagation
            
    finally:
        pass
