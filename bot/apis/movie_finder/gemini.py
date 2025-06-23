# region import

import asyncio
from google import genai
from settings.config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_PROMPT_FIND_MOVIE_WITH_VIDEO, GEMINI_NOT_FOUND

# endregion

client = genai.client.AsyncClient(genai.client.BaseApiClient(api_key=GEMINI_API_KEY))


async def gemini_find_movie(file_path: str) -> str | None:
    
    try:
    
        upload_response = await client.files.upload(file=file_path)
        
        file_id = upload_response.name
        
        for i in range(15):
            file_info = await client.files.get(name=file_id)
            if file_info.state == "ACTIVE":
                break
            await asyncio.sleep(0.5)
        else:
            return None

        response = await client.models.generate_content(
            model=GEMINI_MODEL, 
            contents=[file_info, GEMINI_PROMPT_FIND_MOVIE_WITH_VIDEO]
        )
        return response.text if response.text != GEMINI_NOT_FOUND else None
    
    except Exception as e:
        print(f"Error in Gemini API: {e}")
        return None
