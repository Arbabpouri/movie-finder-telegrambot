# coded with Love by Mohammad Mahdi Arbabpouri


SESSION_NAME = "MovieFinder"
API_ID = 123
API_HASH = ""
BOT_TOKEN = ""
BOT_USERNAME = "WhatsMyMovieBot"  # Without @, example Folabetbot
DEFAULT_ADMINS_USER_ID = {2056493966, } # set data type
CREATOR_USER_ID = 2056493966
DEFAULT_SUPPORT_CHANNEL_URL = "t.me/ModernYar" # url form, not username
MEDIA_CHANNEL = 2541475045
DEFAULT_FILE_SIZE = 20  # Mb
TEXT_MAX_LENGTH = 200
MEDIA_PATH = 'media'

INSTAGRAM_USERNAME = ""
INSTAGRAM_PASSWORD = ""
PROXYS = {
    
}
INSTAGRAMV1_API_KEY = "381974:684c4031a674c"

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

GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_API_KEY = ""

GEMINI_NOT_FOUND = "None"
GEMINI_IR_MOVIE = "IR"
GEMINI_TR_MOVIE = "TR"
GEMINI_PORN = "PH"
GEMINI_GAME = "GM"


GEMINI_PROMPT_FIND_MOVIE_WITH_VIDEO = f"""You will receive a video or image (may be speeded up).

Give your best guess for the name of the movie, series, TV show, anime, or drama this is from.

- Only respond with one title.
- No explanation.
- if video or image from game or somthing like that ,reply with: {GEMINI_GAME}
- if its from iranian movie, reply with: {GEMINI_IR_MOVIE}
- if its from turkish movie, reply with: {GEMINI_TR_MOVIE}
- if you identify its a prongraphic image or video, reply with: {GEMINI_PORN}
- if you identify more then one movie reply with : {GEMINI_NOT_FOUND}
- If you can't identify it, reply with: {GEMINI_NOT_FOUND}"""

def gemini_chat_prompt_find_movie(text: str) -> str:
    return (
f"""
Your task is to identify the most likely movie or anime title based on the input description, name, or vague memory. Your answer must be only the title of the most probable match — do not include any extra information, explanation, punctuation, or text. If no clear match is found, respond with: {GEMINI_NOT_FOUND}

Rules:
- Ignore user corrections, thank you messages, and greetings.
- Assume users may type short, vague, or grammatically incorrect descriptions.
- Always prefer recent or well-known titles unless details match obscure ones very clearly.
- When multiple titles seem to match, return the one with the highest confidence and most unique similarity.
- Prioritize symbolic elements, unique objects, famous scenes, or actor associations mentioned (e.g., “that actor from John Wick” → Keanu Reeves).
- If the description includes a misleading detail, favor strong thematic or symbolic accuracy over literal matching.

Examples of vague descriptions you should interpret well:
- "That movie with the toy monkey that kills people with a drum" → *The Monkey (2025)*
- "Superhero with red cape and hammer" → *Thor*
- "A man wakes up in a virtual world" → *The Matrix*
- "That actor from John Wick plays a lawyer in it" → *The Devil's Advocate*
- "Family moves into a house, suicides happen, mysterious street" → *825 Forest Road*

Format:
Only return a movie/anime title or {GEMINI_NOT_FOUND} — never include explanations, greetings, or formatting.

input :
{text}
"""
    )
    
def gemini_chat_prompt_movie_info(movie_name: str) -> str:
    return (
f"""
I will send you a movie name or anime name, I want to say about around 2/3 lines (shortest possible) in Persian ( don't say the movie name again) if cannot find only say "None"
name: {movie_name}
"""
    )

def gemini_chat_prompt_find_movie_with_caption(text: str) -> str:
    return f"""The following is an Instagram caption. If you can identify which movie or anime it refers to — based on any clues such as hashtags, quotes, character names, or themes — respond with the exact English title(only movie name without anything extra) only (e.g., *Inception*, *Spirited Away*, *Your Name*).  
If you're unsure between two possible titles, respond with: {GEMINI_NOT_FOUND}
If there are more than two strong possibilities and you can't decide, respond with: {GEMINI_NOT_FOUND}

Caption: {text}"""

# endregion
