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
GPT_API_KEY = ""

GPT_NOT_FOUND = "None"

def gpt_prompt_find_movie(text: str) -> str:
    return (
f"""If Plot or Movie name(any language). Reply(in English Only Movie Name without "Movie title:"): – Movie title – If unrelated or not found: {GPT_NOT_FOUND}
Plot Or name: {text}
"""
    )
