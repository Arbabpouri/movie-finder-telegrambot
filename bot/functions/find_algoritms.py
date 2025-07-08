# region imports

import os
import random
from pydantic import BaseModel
from typing import Optional, Any
from buttons.url_buttons import UrlButtons
from apis.ai_chat.gemini_chat import chat_gemini
from apis.ai_chat.gpt_chat import chat_chat_gpt
from apis.movie_finder.find_movie import find_movie
from apis.movie_finder.gemini import gemini_find_movie
from apis.movie_finder.movie_info import get_movie_info
from apis.get_dl_url.scrap_dl_movie_api import check_dl_urls
from settings.database import MovieInfoModel, SessionLocal
from settings.strings import (
    finded_movie, 
    FIND_IRANIAN_MOVIE, 
    FIND_TURKISH_MOVIE,
    FIND_PORN, 
    FIND_GAME,
    DOWNLOAD_REQUEST,
    NO_THANKS_LIST,
    BAD_FIND_RESPONSE
)
from functions.tools import clean_string
from functions.speed_up_video import video_speed_up
from settings.config import (
    BAD_CAPTION,
    GPT_MODEL,
    gpt_prompt_find_movie,
    gpt_prompt_movie_info,
    gemini_chat_prompt_find_movie_less_12_word,
    gemini_chat_prompt_find_movie_more_12_word,
    gemini_chat_prompt_find_movie_less_12_word_round2,
    gemini_chat_prompt_movie_info,
    gemini_chat_prompt_find_movie_with_caption,
    GEMINI_IR_MOVIE,
    GEMINI_TR_MOVIE,
    GEMINI_PORN,
    GEMINI_GAME,
    GEMINI_FINE_RESPONSE,
    GEMINI_DOWNLOAD_REQ,
    GEMINI_THANKS_REQ,
    GEMINI_BAD_FIND,
    GEMINI_PROMPT_FIND_MOVIE_WITH_VIDEO,
    GEMINI_PROMPT_FIND_MOVIE_WITH_PHOTO,
    GEMINI_SUGGESTION_MODE_STARTED_WITH,
    GEMINI_ABOUT_PROBABILITY_MODE_STARTED_WITH,
    GEMINI_MEDIA_PROBABILITY_MODE_STARTED_WITH
)
# endregion


class FindMovieResponse(BaseModel):
    MOVIE_NAME: Optional[str] = None
    TEXT_RESPONSE: Optional[str] = None
    BUTTONS: Optional[Any] = None


# region functions

async def find_movie_info_with_name(
    movie_name: str,
    probability_about_mode: Optional[bool] = False,
    probability_media_mode: Optional[bool] = False,
    suggestion_mode: Optional[bool] = False
    ) -> FindMovieResponse:
    try:
        
        movie_download_urls = await check_dl_urls(movie_name=movie_name)
        buttons = None
        
        if movie_download_urls:

            buttons = UrlButtons.download_movie(movie_download_urls)
        
        with SessionLocal() as session:
            
            movie = session.query(MovieInfoModel).filter_by(name=clean_string(movie_name)).first()

            if movie:
                return FindMovieResponse(
                    MOVIE_NAME=movie_name,
                    TEXT_RESPONSE=await finded_movie(
                        name=movie_name, 
                        year=movie.year, 
                        discription=movie.discription, 
                        probability_about_mode=probability_about_mode,
                        probability_media_mode=probability_media_mode,
                        suggestion_mode=suggestion_mode,
                    ),
                    BUTTONS=buttons
                )
                
            movie_info = await chat_gemini(text=gemini_chat_prompt_movie_info(movie_name=movie_name))

            if not movie_info:
                movie_info = await chat_chat_gpt(text=gpt_prompt_movie_info(movie_name=movie_name), model=GPT_MODEL)

            if not movie_info:
                return FindMovieResponse(MOVIE_NAME=movie_name, TEXT_RESPONSE=await get_movie_info(movie_name=movie_name), BUTTONS=buttons)
            
            movie_model = MovieInfoModel(name=clean_string(movie_name), discription=movie_info)
            session.add(movie_model)
            session.commit()
            
            return FindMovieResponse(
                MOVIE_NAME=movie_name,
                TEXT_RESPONSE=await finded_movie(
                    name=movie_name, 
                    discription=movie_info,
                    probability_about_mode=probability_about_mode,
                    probability_media_mode=probability_media_mode, 
                    suggestion_mode=suggestion_mode
                ),
                BUTTONS=buttons,
            )
    
    except Exception as e:
        print(e)
        return FindMovieResponse()


async def find_movie_with_about(text: str, words_more_limit: Optional[bool] = False) -> FindMovieResponse:
    
    try:
        
        movie_name = None
        
        if words_more_limit:
            movie_name = await chat_gemini(text=gemini_chat_prompt_find_movie_more_12_word(text=text))
        
        else:
            movie_name = await chat_gemini(text=gemini_chat_prompt_find_movie_less_12_word(text=text))
            
            if movie_name == GEMINI_FINE_RESPONSE:
                
                movie_name = await chat_gemini(text=gemini_chat_prompt_find_movie_less_12_word_round2(text=text))

        if not movie_name:
            movie_name = await chat_chat_gpt(gpt_prompt_find_movie(text=text), model=GPT_MODEL)
            
            if not movie_name:
                return FindMovieResponse()

        if movie_name == GEMINI_IR_MOVIE:
            return FindMovieResponse(TEXT_RESPONSE=FIND_IRANIAN_MOVIE)
        
        elif movie_name == GEMINI_TR_MOVIE:
            return FindMovieResponse(TEXT_RESPONSE=FIND_TURKISH_MOVIE)
        
        elif movie_name == GEMINI_BAD_FIND:
            return FindMovieResponse(TEXT_RESPONSE=BAD_FIND_RESPONSE)
        
        elif movie_name == GEMINI_DOWNLOAD_REQ:
            return FindMovieResponse(TEXT_RESPONSE=DOWNLOAD_REQUEST)
        
        elif movie_name == GEMINI_THANKS_REQ:
            return FindMovieResponse(TEXT_RESPONSE=random.choice(NO_THANKS_LIST))
        
        elif movie_name.startswith(GEMINI_SUGGESTION_MODE_STARTED_WITH):
            movie_name = movie_name.replace(GEMINI_SUGGESTION_MODE_STARTED_WITH, "")
            return await find_movie_info_with_name(movie_name=movie_name, suggestion_mode=True)
        
        elif movie_name.startswith(GEMINI_ABOUT_PROBABILITY_MODE_STARTED_WITH):
            movie_name = movie_name.replace(GEMINI_ABOUT_PROBABILITY_MODE_STARTED_WITH, "")
            return await find_movie_info_with_name(movie_name=movie_name, probability_about_mode=True)
        
        else:
            return await find_movie_info_with_name(movie_name=movie_name)
            
    except Exception as e:
        print(e)
        return FindMovieResponse()


async def find_movie_with_media(media: str) -> FindMovieResponse:
    
    try:
        
        speed_up_media = None
        movie_name = None
        
        is_photo = True if media.endswith(('png', 'jpg')) else False
        
        if is_photo:
            movie_name = await gemini_find_movie(file_path=media, text=GEMINI_PROMPT_FIND_MOVIE_WITH_PHOTO)
        
        else:
            speed_up_media = await video_speed_up(video_in_path=media)
            
            if not speed_up_media:
                return FindMovieResponse()
        
            movie_name = await gemini_find_movie(file_path=speed_up_media, text=GEMINI_PROMPT_FIND_MOVIE_WITH_VIDEO)
        
        if movie_name:
            
            if movie_name == GEMINI_IR_MOVIE:
                return FindMovieResponse(TEXT_RESPONSE=FIND_IRANIAN_MOVIE)
            
            elif movie_name == GEMINI_TR_MOVIE:
                return FindMovieResponse(TEXT_RESPONSE=FIND_TURKISH_MOVIE)
            
            elif movie_name == GEMINI_PORN:
                return FindMovieResponse(TEXT_RESPONSE=FIND_PORN)
            
            elif movie_name == GEMINI_GAME:
                return FindMovieResponse(TEXT_RESPONSE=FIND_GAME)
            
            elif movie_name.startswith(GEMINI_MEDIA_PROBABILITY_MODE_STARTED_WITH):
                movie_name = movie_name.replace(GEMINI_MEDIA_PROBABILITY_MODE_STARTED_WITH, "")
                return await find_movie_info_with_name(movie_name=movie_name, probability_media_mode=True)
            
            else:
                return await find_movie_info_with_name(movie_name=movie_name)

        else:
            return FindMovieResponse(MOVIE_NAME=movie_name, TEXT_RESPONSE=await find_movie(media_dir=media))
        
    except Exception as e:
        print(e)
        return FindMovieResponse()
    
    finally:
        
        if speed_up_media and media != speed_up_media and os.path.exists(speed_up_media):
            os.remove(speed_up_media)


async def find_movie_with_caption_hashtag(caption: str, hashtags: list[str] | None = None) -> FindMovieResponse:
    try:
        
        if caption.startswith(BAD_CAPTION):
            caption = ""

        if hashtags:
            caption += "\n\n"
            caption += " ".join(hashtags)
            
        if not caption:
            return FindMovieResponse()
        
        movie_name = await chat_gemini(gemini_chat_prompt_find_movie_with_caption(text=caption))
        if not movie_name:
            return FindMovieResponse()
            
        return await find_movie_info_with_name(movie_name=movie_name)
        
    except Exception as e:
        print(e)
        return FindMovieResponse()


# endregion
