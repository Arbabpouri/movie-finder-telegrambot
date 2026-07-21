from openai import AsyncOpenAI
from settings.config import settings
from settings.prompts import prompts


async def chat_chat_gpt(text: str, model: str) -> str | None:

    try:

        if api_key := settings.OPENAI_API_KEY.get_secret_value():
            
            client = AsyncOpenAI(
                api_key=api_key,
            )

            completion = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {
                        "role": "user",
                        "content": prompts.openai_prompt_find_movie(text=text)
                    },
                ]
            )

            if content := completion.choices[0].message.content:
                if content and content.strip() == settings.OPENAI_NOT_FOUND:
                    return None
                return content
    
        return None
        
    except Exception as e:
        print("error in gpt orginal api : ", e)
        return None
