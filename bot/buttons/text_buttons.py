from telethon import Button


class TextButtonsString:
    RULES = "⚖️|قوانین|⚖️"
    HELP = "🕵️‍♂️|راهنمایی؟|🕵️‍♂️"
    CONTACT_US = "☎️|ارتباط با پشتیبانی|☎️"
    BACK_TO_START = "🔙|بازگشت به منو|🔙"


class TextButtons:

    START_MENU = (
        
        (
            Button.text(text=TextButtonsString.HELP, resize=True, single_use=False),
            Button.text(text=TextButtonsString.RULES, resize=True, single_use=True),
        ),
        (
            Button.text(text=TextButtonsString.CONTACT_US, resize=True, single_use=False),
        ),
    )

