from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


engine = None
SessionLocal: async_sessionmaker[AsyncSession] | None = None


async def init_engine(db_url: str):
    global engine, SessionLocal
    engine = create_async_engine(
        db_url, 
        echo=False, 
        future=True,
        pool_pre_ping=True,
        pool_recycle=3600
    )
    SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    if SessionLocal is None:
        raise RuntimeError("Database is not initialized")
    return SessionLocal
