# region imports

import os
from apis.ai_chat.gemini_chat import chat_gemini
from apis.ai_chat.gpt_chat import chat_chat_gpt
from apis.movie_finder.find_movie import find_movie
from apis.movie_finder.gemini import gemini_find_movie
from apis.movie_finder.movie_info import get_movie_info
from settings.database import MovieInfoModel, SessionLocal
from settings.strings import finded_movie, FIND_IRANIAN_MOVIE, FIND_TURKISH_MOVIE, FIND_PORN, FIND_GAME
from functions.tools import clean_string
from functions.speed_up_video import video_speed_up
from settings.config import (
    BAD_CAPTION,
    GPT_MODEL,
    gpt_prompt_find_movie,
    gpt_prompt_movie_info,
    gemini_chat_prompt_find_movie,
    gemini_chat_prompt_movie_info,
    gemini_chat_prompt_find_movie_with_caption,
    GEMINI_IR_MOVIE,
    GEMINI_TR_MOVIE,
    GEMINI_PORN,
    GEMINI_GAME,
)
# endregion



# region functions

async def find_movie_info_with_name(movie_name: str) -> str | None:
    try:
        
        with SessionLocal() as session:
            
            movie = session.query(MovieInfoModel).filter_by(name=clean_string(movie_name)).first()

            if movie:
                return await finded_movie(name=movie_name, year=movie.year, discription=movie.discription)
                
            movie_info = await chat_gemini(text=gemini_chat_prompt_movie_info(movie_name=movie_name))

            if not movie_info:
                movie_info = await chat_chat_gpt(text=gpt_prompt_movie_info(movie_name=movie_name), model=GPT_MODEL)

            if not movie_info:
                return await get_movie_info(movie_name=movie_name)
            
            movie_model = MovieInfoModel(name=clean_string(movie_name), discription=movie_info)
            session.add(movie_model)
            session.commit()
            return await finded_movie(name=movie_name, discription=movie_info)
    
    
    except Exception as e:
        print(e)
        return None


async def find_movie_with_about(text: str) -> str | None:
    try:
        
        find = await chat_gemini(gemini_chat_prompt_find_movie(text=text))
                    
        if not find:
            find = await chat_chat_gpt(gpt_prompt_find_movie(text=text), model=GPT_MODEL)
            
            if not find:
                return None        
        
        return await find_movie_info_with_name(movie_name=find)
            
    except Exception as e:
        print(e)
        return None


async def find_movie_with_media(media: str) -> str | None:
    try:
        
        speed_up_media = await video_speed_up(video_in_path=media)
        
        if not speed_up_media:
            return None
        
        movie_name = await gemini_find_movie(file_path=speed_up_media)

        if movie_name:
            
            if movie_name == GEMINI_IR_MOVIE:
                return FIND_IRANIAN_MOVIE
            
            elif movie_name == GEMINI_TR_MOVIE:
                return FIND_TURKISH_MOVIE
            
            elif movie_name == GEMINI_PORN:
                return FIND_PORN
            
            elif movie_name == GEMINI_GAME:
                return FIND_GAME
            
            else:
                return await find_movie_info_with_name(movie_name=movie_name)

        else:
            return await find_movie(media_dir=media)
        
    except Exception as e:
        print(e)
        return None
    
    finally:
        
        if speed_up_media and os.path.exists(speed_up_media):
            os.remove(speed_up_media)


async def find_movie_with_caption_hashtag(caption: str, hashtags: list[str] | None = None) -> str | None:
    try:
        
        if caption.startswith(BAD_CAPTION):
            caption = ""

        if hashtags:
            caption += "\n\n"
            caption += " ".join(hashtags)
            
        if not caption:
            return None
        
        movie_name = await chat_gemini(gemini_chat_prompt_find_movie_with_caption(text=caption))
        if not movie_name:
            return None
            
        return await find_movie_info_with_name(movie_name=movie_name)
        
    except Exception as e:
        print(e)
        return None


# endregion
