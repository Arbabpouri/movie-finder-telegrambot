# region imports

from telethon.events import CallbackQuery, NewMessage, StopPropagation
from buttons.text_buttons import TextButtons, TextButtonsString
from buttons.url_buttons import UrlButtons
from functions.filters_functions import filter_user_move
from settings.strings import CONTACT_US
from settings.client import client
from settings.database import SessionLocal, ConfigsModel

# endregion


# region NewMessage Handlers

# NewMessage handler, back to start menu panel
@client.on(event=NewMessage(pattern=fr"({TextButtonsString.RULES})", func=filter_user_move))
async def rules(event: CallbackQuery.Event) -> None:
    
    try:
        with SessionLocal() as session:
            configs = session.query(ConfigsModel).first()
            await event.reply(configs.rules_text, buttons=TextButtons.START_MENU)
    
    finally:
        raise StopPropagation
    
    
# NewMessage handler, back to start menu panel
@client.on(event=NewMessage(pattern=fr"({TextButtonsString.HELP})", func=filter_user_move))
async def help(event: CallbackQuery.Event) -> None:
    
    try:
        with SessionLocal() as session:
            configs = session.query(ConfigsModel).first()
            await event.reply(configs.help_text, buttons=await UrlButtons.support_channel(configs.support_channel_url))
    
    finally:
        raise StopPropagation
    

# NewMessage handler, back to start menu panel
@client.on(event=NewMessage(pattern=fr"({TextButtonsString.CONTACT_US})", func=filter_user_move))
async def contact_us(event: CallbackQuery.Event) -> None:
    
    try:
        await event.reply(CONTACT_US, buttons=UrlButtons.CONTACT_US)
    
    finally:
        raise StopPropagation
    
    
# endregion
