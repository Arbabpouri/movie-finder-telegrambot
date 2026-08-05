import os
import random
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, Any
from buttons.url_buttons import UrlButtons
from apis.ai_chat.gemini_chat import chat_gemini
from apis.ai_chat.gpt_chat import chat_gpt
from apis.movie_finder.gemini import gemini_find_movie
from apis.movie_finder.movie_info import get_movie_info
from apis.get_dl_url.scrap_dl_movie_api import check_dl_urls
from models.movie_model import MovieInfoModel
from settings.database import get_db_session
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
from functions.speed_up_video import video_speed_up
from settings.config import settings
from settings.prompts import prompts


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
        
        async with get_db_session() as session:
            
            statement = select(MovieInfoModel).where(MovieInfoModel.name == movie_name)
            movie = await session.scalar(statement)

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
                
            movie_info = await chat_gemini(text=prompts.gemini_prompt_movie_info(movie_name=movie_name))

            if not movie_info:
                movie_info = await chat_gpt(text=prompts.openai_prompt_movie_info(movie_name=movie_name), model=settings.OPENAI_MODEL)

            if not movie_info:
                return FindMovieResponse(MOVIE_NAME=movie_name, TEXT_RESPONSE=await get_movie_info(movie_name=movie_name), BUTTONS=buttons)
            
            movie_model = MovieInfoModel(name=movie_name, discription=movie_info)
            session.add(movie_model)
            await session.commit()
            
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
        print('error in find movie info with name:', e.__repr__())
        return FindMovieResponse(
            MOVIE_NAME=movie_name,
            TEXT_RESPONSE=await finded_movie(
                name=movie_name,
                probability_about_mode=probability_about_mode,
                probability_media_mode=probability_media_mode,
                suggestion_mode=suggestion_mode
            ),
        )


async def find_movie_with_about(text: str, words_more_limit: Optional[bool] = False) -> FindMovieResponse:
    
    try:
        
        movie_name = None
        
        if words_more_limit:
            movie_name = await chat_gemini(text=prompts.gemini_prompt_find_movie_more_12_word(text=text))
        
        else:
            movie_name = await chat_gemini(text=prompts.gemini_prompt_find_movie_less_12_word(text=text))
            
            if movie_name == settings.GEMINI_FINE_RESPONSE:
                
                movie_name = await chat_gemini(text=prompts.gemini_prompt_find_movie_less_12_word_round2(text=text))

        if not movie_name:
            movie_name = await chat_gpt(prompts.openai_prompt_find_movie(text=text), model=settings.OPENAI_MODEL)
            
            if not movie_name:
                return FindMovieResponse()

        if movie_name == settings.GEMINI_IR_MOVIE:
            return FindMovieResponse(TEXT_RESPONSE=FIND_IRANIAN_MOVIE)
        
        elif movie_name == settings.GEMINI_TR_MOVIE:
            return FindMovieResponse(TEXT_RESPONSE=FIND_TURKISH_MOVIE)
        
        elif movie_name == settings.GEMINI_BAD_FIND:
            return FindMovieResponse(TEXT_RESPONSE=BAD_FIND_RESPONSE)
        
        elif movie_name == settings.GEMINI_DOWNLOAD_REQ:
            return FindMovieResponse(TEXT_RESPONSE=DOWNLOAD_REQUEST)
        
        elif movie_name == settings.GEMINI_THANKS_REQ:
            return FindMovieResponse(TEXT_RESPONSE=random.choice(NO_THANKS_LIST))
        
        elif movie_name.startswith(settings.GEMINI_SUGGESTION_MODE_STARTED_WITH):
            movie_name = movie_name.replace(settings.GEMINI_SUGGESTION_MODE_STARTED_WITH, "")
            return await find_movie_info_with_name(movie_name=movie_name, suggestion_mode=True)
        
        elif movie_name.startswith(settings.GEMINI_ABOUT_PROBABILITY_MODE_STARTED_WITH):
            movie_name = movie_name.replace(settings.GEMINI_ABOUT_PROBABILITY_MODE_STARTED_WITH, "")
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
            movie_name = await gemini_find_movie(file_path=media, text=settings.GEMINI_PROMPT_FIND_MOVIE_WITH_PHOTO)
        
        else:
            speed_up_media = await video_speed_up(video_in_path=media)
            
            if not speed_up_media:
                return FindMovieResponse()
        
            movie_name = await gemini_find_movie(file_path=speed_up_media, text=settings.GEMINI_PROMPT_FIND_MOVIE_WITH_VIDEO)
        
        if movie_name:
            
            if movie_name == settings.GEMINI_IR_MOVIE:
                return FindMovieResponse(TEXT_RESPONSE=FIND_IRANIAN_MOVIE)
            
            elif movie_name == settings.GEMINI_TR_MOVIE:
                return FindMovieResponse(TEXT_RESPONSE=FIND_TURKISH_MOVIE)
            
            elif movie_name == settings.GEMINI_PORN:
                return FindMovieResponse(TEXT_RESPONSE=FIND_PORN)
            
            elif movie_name == settings.GEMINI_GAME:
                return FindMovieResponse(TEXT_RESPONSE=FIND_GAME)
            
            elif movie_name.startswith(settings.GEMINI_MEDIA_PROBABILITY_MODE_STARTED_WITH):
                movie_name = movie_name.replace(settings.GEMINI_MEDIA_PROBABILITY_MODE_STARTED_WITH, "")
                return await find_movie_info_with_name(movie_name=movie_name, probability_media_mode=True)
            
            else:
                return await find_movie_info_with_name(movie_name=movie_name)

        return FindMovieResponse()  # None
        
    except Exception as e:
        print(e)
        return FindMovieResponse()
    
    finally:
        
        if speed_up_media and media != speed_up_media and os.path.exists(speed_up_media):
            os.remove(speed_up_media)


async def find_movie_with_caption_hashtag(caption: str, hashtags: list[str] | None = None) -> FindMovieResponse:
    try:
        
        if caption.startswith(settings.BAD_CAPTION_STARTS_WITH):
            caption = ""

        if hashtags:
            caption += "\n\n"
            caption += " ".join(hashtags)
            
        if not caption:
            return FindMovieResponse()
        
        movie_name = await chat_gemini(prompts.gemini_prompt_find_movie_with_caption(text=caption))
        if not movie_name:
            return FindMovieResponse()
            
        return await find_movie_info_with_name(movie_name=movie_name)
        
    except Exception as e:
        print(e)
        return FindMovieResponse()


# endregion
