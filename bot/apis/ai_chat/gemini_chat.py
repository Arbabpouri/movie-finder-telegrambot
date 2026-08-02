from google import genai
from settings.config import settings


client = genai.client.AsyncClient(api_client=genai.client.BaseApiClient(api_key=settings.GEMINI_API_KEY.get_secret_value()))

async def chat_gemini(text: str) -> str | None:

    try:

        response = await client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=[text]
        )
        
        return response.text if response.text != settings.GEMINI_NOT_FOUND else None
        
    except Exception as e:
        print("error in gemini orginal api : ", e)
        return None
