import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand
from sqlalchemy import select
from .config import load_settings, Settings
from .database import init_engine, get_sessionmaker
from .models import Base, Category, Product
from .handlers_user import router as user_router
from .handlers_admin import router as admin_router


async def set_commands(bot: Bot):
    cmds = [
        BotCommand(command="start", description="Начать"),
        BotCommand(command="admin", description="Админ-панель"),
    ]
    await bot.set_my_commands(cmds)


async def seed_demo_data():
    async with get_sessionmaker()() as session:
        res = await session.execute(select(Category))
        has_cat = res.scalars().first()
        if has_cat:
            return
        cat1 = Category(name="Масла 5W-30", is_active=True)
        cat2 = Category(name="Масла 5W-40", is_active=True)
        session.add_all([cat1, cat2])
        await session.flush()
        session.add_all([
            Product(
                category_id=cat1.id, 
                name="Liqui Moly 5W-30 4L", 
                description="Синтетическое моторное масло.", 
                price_minor=350000, 
                stock=10, 
                is_active=True
            ),
            Product(
                category_id=cat2.id, 
                name="Shell Helix 5W-40 4L", 
                description="Масло для бензиновых и дизельных двигателей.", 
                price_minor=320000, 
                stock=8, 
                is_active=True
            ),
        ])
        await session.commit()


async def main():
    settings: Settings = load_settings()
    await init_engine(settings.db_url)

    # Создаем таблицы
    from .database import engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await seed_demo_data()

    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # dependency injection simple way
    dp["settings"] = settings

    dp.include_router(user_router)
    dp.include_router(admin_router)

    await set_commands(bot)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
