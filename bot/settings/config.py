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
GPT_MODEL = "gpt-4o-mini"
GPT_API_KEY = ""


def gpt_prompt_find_movie(text: str) -> str:
    return (
f"""
من یه خلاصه داستان بهت میگم بدون حرف اضافه فقط توی یه کلمه اسم فیلمیو که بنظرت داستانشو گفتم بهم بگو ، اگرم چیزی پیدا نکردی صرفا بنویس پیدا نشد ، جز این هیچ کاری انجام نده و اگر احساس کردی بجای خلاصه داستان اسم خود فیلم رو نوشتم سال ساخت ، اسم کارگردان و خلاصه داستانشو بگو و اگر هیچکدوم از اینا نبود و یچیز بی ربط بود بنویس لطفا مجدد تلاش کنید

خلاصه داستان : {text}
"""
    )