import httpx
from settings.config import DOWNLOAD_MOVIES_API_URL


async def check_dl_urls(movie_name: str) -> str | None:
    
    try:
        
        async with httpx.AsyncClient(verify=False, follow_redirects=True, timeout=40.0) as session:

            check = await session.get(url=DOWNLOAD_MOVIES_API_URL + movie_name)
            if check.status_code != 200:
                return None
            
            return str(check.url)
    
    except Exception as e:
        print('error in check_dl_urls:', e)
        return None
