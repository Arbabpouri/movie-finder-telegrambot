import aiohttp
import aiofiles
import orjson
import os
from bs4 import BeautifulSoup
from sqlalchemy import select
from settings.strings import finded_movie
from settings.config import settings
from settings.prompts import prompts
from settings.database import get_db_session
from models.movie_model import MovieInfoModel
from apis.ai_chat.gpt_chat import chat_gpt
from apis.ai_chat.gemini_chat import chat_gemini
from functions.tools import clean_string


async def get_movie_info(movie_name: str) -> str:
    """
        get movie name
        return a string from movie info
    """
    
    try:
        
        API_URL = f"https://api.themoviedb.org/3/search/movie?query={movie_name}"
        HEADERS = {
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'accept-language': 'en-US,en;q=0.9,fa;q=0.8',
            'cache-control': 'max-age=0',
            'sec-ch-ua': '"Not;A=Brand";v="8", "Chromium";v="150", "Google Chrome";v="150"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'document',
            'sec-fetch-mode': 'navigate',
            'sec-fetch-site': 'none',
            'sec-fetch-user': '?1',
            'upgrade-insecure-requests': '1',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36'
        }
        
        if not os.path.isfile(settings.TMDB_COOKIE_FILE_PATH.get_secret_value()):
            return await finded_movie(movie_name)
        
        async with aiofiles.open(settings.TMDB_COOKIE_FILE_PATH.get_secret_value(), mode='r') as f:
            cookies_content = await f.read()
        
        COOKIES = orjson.loads(cookies_content)
        
        async with aiohttp.ClientSession() as session:
            
            async with session.get(API_URL, headers=HEADERS, cookies=COOKIES) as response:
                
                if response.status != 200:
                    return await finded_movie(movie_name)
                
                soup = BeautifulSoup(await response.text(), 'html.parser')
                
                all_movies = soup.find_all(
                    'div', 
                    _class='comp:media-card w-full bg-white border border-light-grey hover:border-gray-300 rounded-lg shadow-sm overflow-hidden tight'
                )
                
                if all_movies:
                          
                    for movie in all_movies:

                        title = movie.find('h2', _class='font-semibold text-base/6 m-0 whitespace-normal')
                        title: str = movie.find('span').text() if title else None
                        
                        if title and clean_string(title) == clean_string(movie_name):
                            
                            discription = movie.find('div', _class='mt-4 **:m-0')
                            discription = discription.find('p').text() if discription else None
                            discription = clean_string(discription) if discription else None
                            
                            if discription:
                                async with get_db_session() as session:
                                    statement = select(MovieInfoModel).where(
                                        MovieInfoModel.name == movie_name, 
                                        MovieInfoModel.discription == discription
                                    )
                                    
                                    res = await session.execute(statement)
                                    movie = res.scalar_one_or_none()
                                    
                                    if not movie:
                                    
                                        movie = MovieInfoModel(
                                            name=movie_name,
                                            discription=discription,
                                        )
                                    
                                        session.add(movie)
                                        await session.commit()
                                                        
                            return await finded_movie(
                                name=movie_name,
                                discription=discription,
                            )
                    
                    else:
                        
                        discription = await chat_gemini(text=prompts.gemini_prompt_movie_info(movie_name=movie_name))
                        
                        if not discription:
                        
                            discription = await chat_gpt(
                                text=prompts.openai_prompt_movie_info(movie_name=movie_name),
                                model=settings.OPENAI_MODEL_CHEAP
                            )
                        
                        if discription:
                        
                            async with get_db_session() as session:
                                
                                statement = select(MovieInfoModel).where(
                                    MovieInfoModel.name == movie_name, 
                                    MovieInfoModel.discription == discription
                                )
                                    
                                res = await session.execute(statement)
                                movie = res.scalar_one_or_none()
                                
                                if not movie:
                                
                                    movie = MovieInfoModel(
                                        name=movie_name,
                                        discription=discription,
                                    )
                                    
                                    await session.add(movie)
                                    await session.commit()
                        
                        return await finded_movie(
                            name=movie_name,
                            discription=discription,
                        )
                
                return await finded_movie(movie_name)
                
    except Exception as e:
        print("error in get_movie_info : ", e)
        return await finded_movie(movie_name)
