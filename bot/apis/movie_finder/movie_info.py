import aiohttp
import re
from settings.strings import finded_movie
from settings.config import GPT_MODEL_CHEAP, gpt_prompt_movie_info, gemini_chat_prompt_movie_info
from settings.database import SessionLocal, MovieInfoModel
from apis.ai_chat.gpt_chat import chat_chat_gpt
from apis.ai_chat.gemini_chat import chat_gemini



def clean_string(input_str):
    pattern = r'[^\u0600-\u06FF\uFB8A\u067E\u0686\u06AF\u200C\u200Fa-zA-Z0-9]'
    cleaned_str = re.sub(pattern, '', input_str)
    return cleaned_str.lower().strip()


async def get_movie_info(movie_name: str) -> str:
    """
        get movie name
        return a string from movie info
    """
    
    try:
        
        API_URL = f"https://api.themoviedb.org/3/search/movie?query={movie_name}"
        HEADERS = {
            "Authorization": "Bearer eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiIxYTJlOTk0MmVjMDQ5YWExNjU1Y2NjYTA1M2E5N2YzNCIsIm5iZiI6MTc0Nzg5NzQyOC42NjIwMDAyLCJzdWIiOiI2ODJlY2M1NGQ1MzFlNGI5NDE2ODQ2NGQiLCJzY29wZXMiOlsiYXBpX3JlYWQiXSwidmVyc2lvbiI6MX0.sAczjQONFEjokXUv2D1oTrAR-TQ3n7J1hN8DMNiGq34",
            
        }
        
        async with aiohttp.ClientSession() as session:
            
            async with session.get(API_URL, headers=HEADERS) as response:
                
                if response.status != 200:
                    return await finded_movie(movie_name)
                
                data = await response.json()
                
                if data and data.get('results', None):
                    
                    results = data.get('results', None)
                                        
                    for result in results:
                        
                        title: str = result.get('title', None)
                        
                        if title and clean_string(title) == clean_string(movie_name):
                            year = result.get('release_date', None)
                            if year:
                                year = year.split('-')[0]
                            
                            discription = result.get('overview', None)
                            
                            if discription:
                                with SessionLocal() as session:
                                    movie = MovieInfoModel(
                                        name=movie_name,
                                        year=year,
                                        discription=discription,
                                    )
                                
                                session.add(movie)
                                session.commit()
                                                        
                            return await finded_movie(
                                name=movie_name,
                                year=year,
                                discription=result.get('overview', None),
                            )
                    
                    else:
                        
                        discription = await chat_gemini(
                            text=gemini_chat_prompt_movie_info(movie_name=movie_name),
                        )
                        
                        if not discription:
                        
                            discription = await chat_chat_gpt(
                                text=gpt_prompt_movie_info(movie_name=movie_name),
                                model=GPT_MODEL_CHEAP
                            )
                        
                        if discription:
                        
                            with SessionLocal() as session:
                                movie = MovieInfoModel(
                                    name=movie_name,
                                    discription=discription,
                                )
                                
                                session.add(movie)
                                session.commit()
                        
                        return await finded_movie(
                            name=movie_name,
                            discription=discription,
                        )
                
                return await finded_movie(movie_name)
                
    except Exception as e:
        print("error in get_movie_info : ", e)
        return await finded_movie(movie_name)
