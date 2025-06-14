# coded with Love by Mohammad Mahdi Arbabpouri


SESSION_NAME = "MovieFinder"
API_ID = 123
API_HASH = ""
BOT_TOKEN = ""
BOT_USERNAME = "WhatsMyMovieBot"  # Without @, example Folabetbot
MEDIA_PATH = r"media"
DEFAULT_ADMINS_USER_ID = {2056493966, } # set data type
CREATOR_USER_ID = 2056493966
DEFAULT_SUPPORT_CHANNEL_URL = "t.me/ModernYar" # url form, not username
MEDIA_CHANNEL = 2552559419
DEFAULT_FILE_SIZE = 20  # Mb
TEXT_MAX_LENGTH = 200

INSTAGRAM_USERNAME = ""
INSTAGRAM_PASSWORD = ""
PROXYS = {
    
}
INSTAGRAMV1_API_KEY = ""

BAD_CAPTION = (
    "The Turk",
    "Bmw",
)


# region GPT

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
    
# endregion


# region Gemini

GEMINI_MODEL = "gemini-2.5-flash-preview-05-20"
GEMINI_API_KEY = ""
GEMINI_NOT_FOUND = "None"
GEMINI_PROMPT_FIND_MOVIE_WITH_VIDEO = f"I will send a Video or image, Only say the movie name(only the name, without anything extra )if you cannot find the movie just say {GEMINI_NOT_FOUND} (without anything extra)"


def gemini_chat_prompt_find_movie(text: str) -> str:
    return (
f"""
I will send you input if you identify the movie or anime only say the name (Without extra, only the name), the input can be the plot or movie name ،‌ if cannot find only say "None"
You Have to only answer with the movie name without anything extra
input : {text}
"""
    )
   
    
def gemini_chat_prompt_movie_info(movie_name: str) -> str:
    return (
f"""
I will send you a movie name or anime name, I want to say about around 3/4 lines (not more) in Persian ( don't say the movie name again) if cannot find only say "None"
name: {movie_name}
"""
    )


def gemini_chat_prompt_find_movie_with_caption(text: str) -> str:
    return (
        f"I will send you a description (it may have a lot of hashtags about cars; ignore them and ignore anything about cars and football players, also if you find a character name that means a movie or anime check it) of an Instagram reel. If you find the movie name or anime name, just say it (only the full movie/anime name, nothing extra). If you cannot find it, just say {GEMINI_NOT_FOUND} And also if you have multiple-choice say {GEMINI_NOT_FOUND}\n"
        f"Description : {text}"
    )

# endregion
