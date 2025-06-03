from openai import AsyncOpenAI
from settings.config import GPT_API_KEY, gpt_prompt_find_movie, GPT_NOT_FOUND

async def chat_chat_gpt(text: str, model: str) -> str | None:

    try:

        if GPT_API_KEY:
            
            client = AsyncOpenAI(
                api_key=GPT_API_KEY,
            )

            completion = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {
                        "role": "user",
                        "content": gpt_prompt_find_movie(text)
                    },
                ]
            )

            if content := completion.choices[0].message.content:
                if content and content.strip() == GPT_NOT_FOUND:
                    return None
                return content
    
        return None
        
    except Exception as e:
        print("error in gpt orginal api : ", e)
        return None
