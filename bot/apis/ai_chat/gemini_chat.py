# region imports

from google import genai
from settings.config import gemini_chat_prompt_find_movie, GEMINI_NOT_FOUND, GEMINI_API_KEY, GEMINI_MODEL

# endregion

# region functions

client = genai.client.AsyncClient(api_client=genai.client.BaseApiClient(api_key=GEMINI_API_KEY))

async def chat_gemini(text: str) -> str | None:

    try:

        response = await client.models.generate_content(
            model=GEMINI_MODEL,
            contents=[text]
        )
        
        return response.text if response.text != GEMINI_NOT_FOUND else None
        
    except Exception as e:
        print("error in gpt orginal api : ", e)
        return None


# endregion
