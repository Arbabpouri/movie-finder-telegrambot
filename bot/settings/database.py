from typing import Type
from contextlib import asynccontextmanager
from sqlalchemy.orm import DeclarativeBase, mapped_column, Mapped
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from settings.config import settings


class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True)


from models import *    


_engine = create_async_engine(settings.POSTGRESQL_DSN.encoded_string(), echo=False, future=True)
_AsyncSessionLocal: Type[AsyncSession] = async_sessionmaker(
    bind=_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

@asynccontextmanager
async def get_db_session():
    
    async with _AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            print('error in db session :', e)
            await session.rollback()
            raise


async def default_data() -> None:

    async with get_db_session() as session:

        for admin_id in settings.DEFAULT_ADMINS_USER_ID:
            statement = select(UserModel).where(UserModel.user_id == admin_id)
            result = await session.execute(statement=statement)
            user = result.scalar_one_or_none()
            if not user:
                new_admin = UserModel(user_id=admin_id, is_admin=True)
                session.add(new_admin)
            
        await session.commit()
