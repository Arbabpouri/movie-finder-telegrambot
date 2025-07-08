from telethon import Button
from buttons.inline_buttons import InlineButtons
from settings.database import ChannelModel



class UrlButtonString:
    DOWNLOAD_MOVIES = "🍿 دانلود فیلم"


class UrlButtons:
    
    @staticmethod
    async def channels_locked(channels: list[ChannelModel], invited_user_id: int | None = None):
                
        buttons = []

        for channel in channels:
            
            buttons.append(
                (
                    Button.url(text=channel.channel_name, url=channel.channel_url),
                )
            )

        buttons.append(
            (
                InlineButtons.check_joined(invited_user_id),
            )
        )

        return buttons

    @staticmethod
    def download_movie(url: str):
        return (
            (
                Button.url(text=UrlButtonString.DOWNLOAD_MOVIES, url=url),
            ),
        )
        