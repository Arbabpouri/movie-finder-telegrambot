# region imports

from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from telethon.types import PeerChannel
from buttons.text_buttons import TextButtons, TextButtonsString
from functions.filters_functions import filter_user_move
from settings.client import client
from settings.strings import MEDIA_NOT_FOUND
from settings.database import SessionLocal, MovieModel
from settings.config import MEDIA_CHANNEL
from apis.downloaders.instagram import instagram_client
from apis.movie_finder.find_movie import find_movie

# endregion


# region NewMessage Handlers


# NewMessage handler, get instagram url
@client.on(event=NewMessage(pattern=r"https?:\/\/(?:www\.)?instagram\.com\/(?:stories|s)\/([^\/?#&]+)|reel\/([^\/?#&]+)|p\/([^\/?#&]+).*", func=filter_user_move))
async def get_insta_url(event: Message) -> None:
    
    try:
        url = str(event.message.message)
        
        with SessionLocal() as session:
            obj = session.query(MovieModel).filter_by(url=url).first()
            
            if obj:
                
                get_msg = client.get_messages(ids=obj.msg_id)
                if get_msg:
                    await client.send_message(event.chat_id, get_msg)
                    return
                
                session.delete(obj)
                session.commit()
            
            media = instagram_client(url)
            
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
    
    finally:
        raise StopPropagation
    

# endregion
