# coded with Love by Mohammad Mahdi Arbabpouri


SESSION_NAME = "MovieFinder"
API_ID = 123
API_HASH = ""
BOT_TOKEN = ""
BOT_USERNAME = "BotFather"  # Without @, example Folabetbot
DEFAULT_ADMINS_USER_ID = {2056493966, } # set data type
CREATOR_USER_ID = 2056493966
DEFAULT_SUPPORT_CHANNEL_URL = "t.me/ModernYar" # url form, not username
MEDIA_CHANNEL = 2552559419
DEFAULT_FILE_SIZE = 20  # Mb
TEXT_MAX_LENGTH = 200

GPT_MODEL = "gpt-4.1"
GPT_MODEL_CHEAP = "gpt-4.1-nano"
GPT_API_KEY = ""
GPT_NOT_FOUND = "None"

def gpt_prompt_find_movie(text: str) -> str:
    return (
f"""If Plot or Movie name(any language). Reply(in English Only Movie Name without "Movie title:"): – Movie title – If unrelated or not found: {GPT_NOT_FOUND}
Plot Or name: {text}
"""
    )
    
def gpt_prompt_movie_info(movie_name: str) -> str:
    return (
f"""
This is the name of the series: {movie_name}
Write in just 4 lines. Not more lines about it and give it to me. Don't say anything else, just write the synopsis.
Only 4 line not more . ONLY IN 4 LINe
"""
    )
    
GEMINI_MODEL = "gemini-2.5-flash-preview-05-20"
GEMINI_API_KEY = ""
GEMINI_NOT_FOUND = "None"
GEMINI_PROMPT = f"Movie name ? (Without extra only movie name) if cannot find say {GEMINI_NOT_FOUND}"