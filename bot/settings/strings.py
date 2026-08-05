from googletrans import Translator
from typing import Iterable, Optional
from models.channel_model import ChannelModel
from models.user_model import UserModel
from settings.config import settings
from settings.client import client, bot_info

# region functions

async def translate_to(text: str, to: Optional[str] = 'fa') -> str:
    async with Translator() as translator:
        translated = await translator.translate(text, dest='fa')
        return translated.text


async def finded_movie(
    name: str | None = None, 
    director: str | None = None,
    actors: str | None = None,
    year: int | str | None = None,
    country: str | None = None, 
    genre: str | None = None, 
    discription: str | None = None,
    probability_about_mode: Optional[bool] = False,
    probability_media_mode: Optional[bool] = False,
    suggestion_mode: Optional[bool] = False,
    ) -> str:

    text = ""
    if probability_about_mode: text += f"**توصیفت اونقدر دقیق نبود حتما [آموزش کار با توصیف](https://t.me/WhatsMyMovie/7) رو چک کن ولی نزدیک ترین حدسی که میتونم‌ بزنم‌ اینه 👇🏻**\n\n"
    if probability_media_mode: text += "**ویدیو یا عکسی که ارسال کردی رو نتونستم با فیلمی توی دیتابیسم تطابق بدم ولی نزدیک ترین حدسم اینه 👇🏻**\n\n"
    if suggestion_mode: text += "**حتماً، با توجه به سبکی که گفتی میتونم بهت فیلم زیر رو پیشنهاد بدم👇🏻**\n\n"
    if name: text += f"**🎬 نام فیلم :** {name}\n"
    if director: text += f"**🎭 کارگردان :** {director}\n"
    if actors: text += f"**🎭 بازیگران :** {actors}\n"
    if year: text += f"**🏗 سال ساخت :** {year}\n"
    if country: text += f"**🌏 کشور سازنده : {country}\n"
    if genre: text += f"**🔆 ژانر : {genre}\n\n"
    if discription: 
        t = await translate_to(discription)
        
        text += f"\n**📜 توضیحات : **{t if t else discription}\n\n"
    
    bot_information = await bot_info()
    text += f"@{bot_information.username}"
        
    return text


def time_limit(limit: int | float) -> str:
    return f"⌛ شما به تازگی از ربات استفاده کردید لطفا {int(limit)} ثانیه دیگر مجدد تست کنید" 


def bot_stats(users: int, channels: int) -> str:
    return (
        f"🫂 | کاربران : {users}\n"
        f"🔐 | کانال های قفل شده : {channels}\n"
    )


def show_admins(admins: Iterable[UserModel]) -> str:
    message = "👥 ادمین ها : \n\n"
    for index, admin in enumerate(admins):
        message += f"👤 <b>{index}</b> - <code>{admin.user_id}</code> \n"

    return message


def message_sended(success_num: int) -> str:
    return f"👥 پیام شما با موفقیت برای {success_num} نفر ارسال شد"


def channel_deleted(channel: ChannelModel) -> str:
    return (
        "📌 کانال به مشخصات زیر به خاطر حذف ربات از ادمین ها دیلیت شد\n\n"
        f"🔸 id : {channel.channel_id}\n"
        f"🔸 title : {channel.channel_name}\n"
        f"🔸 url : {channel.channel_url}\n"
    )


def referral_bonus(invited_user_id: int, amount: int) -> str:
    return (
        f"💰 کاربر عزیز شما زیر مجموعه جدید گرفتید به ایدی <code>{invited_user_id}</code> و مقدار {amount:,} به شما داده شد"
    )


def user_info(user: UserModel) -> str:
    return (
        f"📌 کاربر با ایدی عددی : {user.user_id}\n"
    )

# endregion

# region variable

START_MENU = """سلام 👋🏻 
من بهت کمک میکنم هر فیلمی که دنبالشی رو پیدا کنی 🎞 ، فقط بهم یکی از اینارو بفرست :

لینک ریلز اینستا 📎
هرچی که از فیلم یادته 👁‍🗨
یه ویدیو یا ادیت 🖥
یه عکس 📸

دفترچه راهنما ربات 👇🏻
https://t.me/WhatsMyMovie/9"""
WARN_IN_START = "**🔴 حتما قبل از استفاده از ربات قوانین ربات رو مطالعه کنید تا بتونید بهترین تجربه رو داشته باشید :)\n\nhttps://t.me/WhatsMyMovie/9**"
FIND_IRANIAN_MOVIE = "**متاسفانه ربات واتس‌مای‌مووی از فیلمای ایرانی پشتیبانی نمیکنه :(**"
FIND_TURKISH_MOVIE = "**متاسفانه ربات واتس‌مای‌مووی از فیلمای ترکی پشتیبانی نمیکنه :(**"
FIND_PORN = "**🔴 هشدار\nدرصورت استفاده مجدد از محتوا پورنوگرافیک از ربات مسدود خواهید شد.**"
FIND_GAME = "**اگه میخای با عکس بازی ازش فیلم در بیارم باید برم کریستالمو روشن کنم 🧙‍♂🔮**"
ADMIN_PANEL = "💢 به پنل ادمین خوش آمدید"
CONTACT_US = "💬 تنها جهت پیگیری برداشتتان پیام دهید👇"
OTHER_URL_ERROR = "**ربات فعلا فقط لینک های مستقیم از اینستاگرام رو پشتیبانی میکنه :)**"
SELECT = "⭕️ یک مورد را انتخاب کنید👇"
BACKED = "🔙 بازگشتید"
NEW_UPDATE = "💭 در اپدیت های بعدی اضافه میشود"
CANCELED = "❤ عملیات با موفقیت کنسل شد"
DELETED = "❌ با موفقیت حذف شد"
ADDED = "✅ با موفقیت اضافه شد"
NO_YOU = "⛔ نمیتوانید روی خود کاری کنید"
IS_CREATOR = "⛔ ایشان سازنده ربات است"
USER_EXIST = "👤 این شخص در لیست وجود دارد"
USER_NOT_EXIST = "👤 این شخص در لیست وجود ندارد, دقت کنید"
ENTER_USER_ID = f"🔢 لطفا ایدی عددی را ارسال کنید"
ENTER_TEXT = f"📜 لطفا متن را ارسال کنید : "
ENTER_VALUE = f"📊 لطفا مقدار را وارد کنید : "
ADD_CHANNEL = f"📌 لطفا ابتدا ربات را در کانال ادمین کرده و سپس یک پیام از کانال برای ربات فورارد کنید "
ENTER_URL = f"🔑 لطفا لینک را ارسال کنید : "
PLEASE_START_BOT = "⚠ باید اول ربات را استارت کند"
ENTER_NUMBER = "⛔ فقط مقدار عددی وارد کنید ⛔"
BOT_NOT_ADMIN = "🤖 ربات ادمین نیست"
ERROR = "⁉💔 مشکلی پیش امد لطفا مجدد تلاش کنید و اگر چندمین بار است این پیام را میبینید به برنامه نویس گزارش کنید"
UPDATED = "💥 اپدیت شد"
TEXT_IS_LONG = f"❌ تعداد کاراکتر های ارسالی زیاد است لطفا کوتاه تر کنید\nحداکثر کاراکتر مجاز {settings.TEXT_MAX_LENGTH} کاراکتر است"
ENTER_MESSAGE = "💎 لطفا پیام خود را ارسال کنید"
SENDING = "📌 درحال ارسال . . ."
CHANNEL_ALREADY_EXIST = "⚠ این کانال وجود دارد لطفا کانال دیگری را ارسال کنید"
JOIN_TO_CHANNELS = "⚠ برای فعالیت در ربات باید عضو کانال های زیر بشوید"
NOT_SEND = "🧶 پیام ارسال نشد, احتمالا ربات را بلاک کرده است"
MEDIA_NOT_FOUND = """ویدیو پیدا نشد. 
مطمعن شید پیج خصوصی نباشه یا ویدیو پاک نشده باشه و یا ویدیو ارسالی بیشتر از 1 دقیقه و سی ثانیه نباشد"""
MOVIE_NOT_FOUND = """🎥 فیلمی یافت نشد
حتما ویدیو و متن اموزشی رو برسی کنید : 
https://t.me/WhatsMyMovie/9"""
BAD_FIND_RESPONSE = (
    "**اوه واقعا شرمندتم ، حتما توی اپدیتای بعدی رفعش می‌کنم 😄**\n\n"

    "[اموزش‌ کار با ربات](https://t.me/WhatsMyMovie/9)"
)
NO_THANKS_LIST = (
    "**قابلتو نداشت ، ولی طبق قوانین ربات نباید ازم تشکر کنی ♥**\n\n[آموزش کار با ربات](https://t.me/WhatsMyMovie/9)",
    "**انجام وظیفست ، ولی طبق قوانین ربات نباید ازم تشکر کنی ♥️**\n\n[آموزش کار با ربات](https://t.me/WhatsMyMovie/9)",
    "**قابلتو نداشت کاری نکردم که ، ولی طبق قوانین ربات نباید ازم تشکر کنی ♥️**\n\n[آموزش کار با ربات](https://t.me/WhatsMyMovie/9)",
)
DOWNLOAD_REQUEST = "**عزیزم فعلا قابلیت دانلود مستقیم از ربات فراهم نیست ولی بزودی میتونید لینک مستقیم دانلود رو بگیرید 🙂**"
PLEASE_WAIT = "⌛️"
LARGE_SIZE = f"🎍 حجم فایل ارسالی زیاد است, حداکثر حجم باید {settings.DEFAULT_FILE_SIZE_MB} مگابایت باشد"
LIMIT_FINISHED = "🎨 الان میتوانید ارسال کنید"
MEDIA_SENDED_NOT_SUPPORT = "**درحال حاظر فقط ویدیو و عکس و ریلز پشتیبانی میشود ♥️**"

# endregion
