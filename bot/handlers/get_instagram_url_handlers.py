# region imports

from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from telethon.types import PeerChannel
from buttons.text_buttons import TextButtons, TextButtonsString
from functions.filters_functions import filter_user_move
from settings.client import client
from settings.strings import MEDIA_NOT_FOUND, PLEASE_WAIT
from settings.database import SessionLocal, MovieModel
from settings.config import MEDIA_CHANNEL
from apis.downloaders.instagram import instagram_client
from apis.movie_finder.find_movie import find_movie
import os

# endregion


# region NewMessage Handlers


# NewMessage handler, get instagram url
@client.on(event=NewMessage(pattern=r"https?:\/\/(?:www\.)?instagram\.com\.*", func=filter_user_move))
async def get_insta_url(event: Message) -> None:
    
    try:
        url = str(event.message.message)
        media = None
        
        wait_msg = await event.reply(PLEASE_WAIT)
        
        with SessionLocal() as session:
            obj = session.query(MovieModel).filter_by(url=url).first()
            
            if obj:
                
                get_msg = await client.get_messages(PeerChannel(MEDIA_CHANNEL), ids=obj.msg_id)
                if get_msg:
                    await client.send_message(event.chat_id, get_msg)
                    return
                
                session.delete(obj)
                session.commit()
            
            media = await instagram_client(url)
            
            if not media.MEDIAS:
                await event.reply(MEDIA_NOT_FOUND)
                return
            
            find = find_movie(media.MEDIAS[0])
            media.CAPTION = find
            
            msg = await client.send_file(event.chat_id, file=media.MEDIAS[0], caption=media.CAPTION)
            msg = await client.send_message(PeerChannel(MEDIA_CHANNEL), msg)
            
            obj = MovieModel(url=url, msg_id=msg.id)
            session.add(obj)
            session.commit()
    
    except Exception as e:
        print(e)
    
    finally:
        await wait_msg.delete()
        if media and os.path.exists(media.MEDIAS[0]):
            os.remove(media.MEDIAS[0])
        raise StopPropagation
    

# endregion
