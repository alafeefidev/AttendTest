from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from .config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True, # logging
)
async_session = async_sessionmaker(
    engine,
    expire_on_commit=False, # https://github.com/sqlalchemy/sqlalchemy/discussions/11495
    autocommit=False, # All commits are transactions
    autoflush=False, # No auto flushing, manual flusing needed before accessing values
)

class Base(DeclarativeBase):
    pass

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        try:
            yield session
            # await session.commit() // not needed now
        except Exception:
            await session.rollback()
            raise
