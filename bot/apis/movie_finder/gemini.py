# region import

import time
from google import genai
from settings.config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_PROMPT, GEMINI_NOT_FOUND

# endregion

client = genai.Client(api_key=GEMINI_API_KEY)

async def gemini(file_path: str) -> str | None:
    
    try:
    
        upload_response = client.files.upload(file=file_path)

        file_id = upload_response.name
        
        for i in range(10):
            file_info = client.files.get(name=file_id)
            if file_info.state == "ACTIVE":
                print(file_info.state)
                break
            time.sleep(2)

        response = client.models.generate_content(
            model=GEMINI_MODEL, 
            contents=[file_info, GEMINI_PROMPT]
        )
        
        return response if response != GEMINI_NOT_FOUND else None
    except Exception as e:
        print(f"Error in Gemini API: {e}")
        return None
