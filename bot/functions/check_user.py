from sqlalchemy import select
from telethon.tl.functions.channels import GetParticipantRequest
from telethon.types import PeerUser, PeerChannel
from telethon.errors import UserNotParticipantError, ChatAdminRequiredError, ChannelPrivateError
from settings.database import get_db_session
from typing import Optional
from models import ChannelModel, UserModel
from settings.client import client
from settings.config import settings
from settings.strings import channel_deleted, JOIN_TO_CHANNELS, WARN_IN_START
from buttons.url_buttons import UrlButtons



async def check_join(user_id: int, send_message: Optional[bool] = False, invited_by_user: int | None = None) -> bool:

    async with get_db_session() as session:

        statement = select(ChannelModel)
        result = await session.execute(statement)
        channels = result.scalars().all()

        if not channels:
            return True

        not_joined = []

        for channel in channels:

            try:

                await client(GetParticipantRequest(PeerChannel(channel.channel_id), PeerUser(int(user_id))))

            except UserNotParticipantError:
                not_joined.append(channel)
            
            except (ChatAdminRequiredError, ChannelPrivateError):
                try:
                    await client.send_message((settings.CREATOR_USER_ID), message=channel_deleted(channel))
                except Exception as e:
                    print(e)
                    
                await session.delete(channel)

            except Exception as e:
                print(e)
                return True
        
        await session.commit()

        
        if not not_joined:
            return True

        try:
            if send_message and not_joined:
                await client.send_message(PeerUser(user_id), JOIN_TO_CHANNELS, buttons=await UrlButtons.channels_locked(not_joined, invited_user_id=invited_by_user))
        except Exception as e:
            print("error in send message for join channel : ". e)
        finally:
            return False

async def check_user(user_id: int, invited_by_user_id: int | None = None) -> bool:
    is_joined = await check_join(user_id=user_id, send_message=True)
    async with get_db_session() as session:

        statement = select(UserModel).where(UserModel.user_id == int(user_id))
        result = await session.execute(statement)
        user = result.scalar_one_or_none()
        
        if invited_by_user_id or (user and user.invited_by):
            statement_get_inviter = select(UserModel).where(
                UserModel.user_id == int(invited_by_user_id or user.invited_by)
            )
            result_get_inviter = await session.execute(statement_get_inviter)
            invited_by_user_id = result_get_inviter.scalar_one_or_none()
            
        if not user:
            user = UserModel(
                user_id=int(user_id), 
                invited_by=invited_by_user_id.user_id if invited_by_user_id else None, 
                referral_active=False if invited_by_user_id != None else None, 
            )
            msg = await client.send_message(PeerUser(user_id), message=WARN_IN_START, link_preview=False)
            await client.pin_message(PeerUser(user_id), msg)
            await session.add(user)
            await session.commit()
        
        if not is_joined:
            return False
            
        return True
