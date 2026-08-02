import asyncio
from google import genai
from settings.config import settings


client = genai.client.AsyncClient(genai.client.BaseApiClient(api_key=settings.GEMINI_API_KEY.get_secret_value()))


async def gemini_find_movie(file_path: str, text: str) -> str | None:
    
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
            model=settings.GEMINI_MODEL, 
            contents=[file_info, text]
        )
        return response.text if response.text != settings.GEMINI_NOT_FOUND else None
    
    except Exception as e:
        print(f"Error in Gemini API: {e}")
        return None
