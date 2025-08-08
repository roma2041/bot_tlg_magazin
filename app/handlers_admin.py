from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from sqlalchemy import select, update
from .config import Settings
from .database import get_sessionmaker
from .models import Category, Product, Order
from .keyboards import admin_main_kb

router = Router(name="admin")


def is_admin(user_id: int, settings: Settings) -> bool:
    return user_id in settings.ADMIN_IDS


@router.message(Command("admin"))
async def admin_panel(m: Message, settings: Settings):
    if not is_admin(m.from_user.id, settings):
        return
    await m.answer("Админ-панель:", reply_markup=admin_main_kb())


@router.callback_query(F.data.startswith("admin:"))
async def admin_actions(cq: CallbackQuery, settings: Settings):
    if not is_admin(cq.from_user.id, settings):
        await cq.answer("Нет доступа", show_alert=True)
        return

    action = cq.data.split(":")[1]

    if action == "cats":
        async with get_sessionmaker()() as session:
            res = await session.execute(select(Category).order_by(Category.name))
            cats = res.scalars().all()
        if not cats:
            await cq.message.edit_text("Категорий нет.", reply_markup=admin_main_kb())
        else:
            text = "Категории:\n" + "\n".join(
                f"- [{c.id}] {c.name} ({'on' if c.is_active else 'off'})" 
                for c in cats
            )
            await cq.message.edit_text(text, reply_markup=admin_main_kb())
        await cq.answer()
        return

    if action == "prods":
        async with get_sessionmaker()() as session:
            res = await session.execute(
                select(Product).order_by(Product.id.desc()).limit(20)
            )
            prods = res.scalars().all()
        if not prods:
            await cq.message.edit_text("Товаров нет.", reply_markup=admin_main_kb())
        else:
            text = "Последние товары:\n" + "\n".join(
                f"- [{p.id}] {p.name} — {p.price_minor/100:.2f} "
                f"({'on' if p.is_active else 'off'}, stock={p.stock})"
                for p in prods
            )
            await cq.message.edit_text(text, reply_markup=admin_main_kb())
        await cq.answer()
        return

    if action == "orders":
        async with get_sessionmaker()() as session:
            res = await session.execute(
                select(Order).order_by(Order.created_at.desc()).limit(20)
            )
            orders = res.scalars().all()
        if not orders:
            await cq.message.edit_text("Заказов нет.", reply_markup=admin_main_kb())
        else:
            text = "Последние заказы:\n" + "\n".join(
                f"- #{o.id} user={o.user_id} {o.total_minor/100:.2f} "
                f"{o.status}/{o.payment_status}"
                for o in orders
            )
            await cq.message.edit_text(text, reply_markup=admin_main_kb())
        await cq.answer()
        return

    if action == "add_cat":
        await cq.message.edit_text("Отправьте название категории одной строкой:")
        _admin_state[cq.from_user.id] = {"await": "cat_name"}
        await cq.answer()
        return

    if action == "add_prod":
        await cq.message.edit_text(
            "Добавление товара по шагам:\n"
            "1) Название\n2) Описание\n3) Цена (в рублях, число)\n"
            "4) Остаток (число)\n5) ID категории\n"
            "6) Фото (ответьте на финальном шаге любым фото — необязательно)"
        )
        _admin_state[cq.from_user.id] = {"await": "prod_name"}
        await cq.answer()
        return


_admin_state: dict[int, dict] = {}


@router.message(F.text & F.from_user.func(lambda u: _admin_state.get(u.id, {}).get("await") == "cat_name"))
async def add_category_name(m: Message):
    name = m.text.strip()
    async with get_sessionmaker()() as session:
        c = Category(name=name, is_active=True)
        session.add(c)
        await session.commit()
    _admin_state.pop(m.from_user.id, None)
    await m.answer(f"Категория «{name}» добавлена.", reply_markup=admin_main_kb())


@router.message(F.text & F.from_user.func(lambda u: _admin_state.get(u.id, {}).get("await") == "prod_name"))
async def add_prod_name(m: Message):
    st = _admin_state[m.from_user.id]
    st["name"] = m.text.strip()
    st["await"] = "prod_desc"
    await m.answer("Описание:")


@router.message(F.text & F.from_user.func(lambda u: _admin_state.get(u.id, {}).get("await") == "prod_desc"))
async def add_prod_desc(m: Message):
    st = _admin_state[m.from_user.id]
    st["description"] = m.text.strip()
    st["await"] = "prod_price"
    await m.answer("Цена (в рублях):")


@router.message(F.text.regexp(r"^\d+(\.\d{1,2})?$") & F.from_user.func(lambda u: _admin_state.get(u.id, {}).get("await") == "prod_price"))
async def add_prod_price(m: Message):
    st = _admin_state[m.from_user.id]
    rub = float(m.text.replace(",", "."))
    st["price_minor"] = int(round(rub * 100))
    st["await"] = "prod_stock"
    await m.answer("Остаток (целое число):")


@router.message(F.text.regexp(r"^\d+$") & F.from_user.func(lambda u: _admin_state.get(u.id, {}).get("await") == "prod_stock"))
async def add_prod_stock(m: Message):
    st = _admin_state[m.from_user.id]
    st["stock"] = int(m.text)
    st["await"] = "prod_cat"
    await m.answer("ID категории:")


@router.message(F.text.regexp(r"^\d+$") & F.from_user.func(lambda u: _admin_state.get(u.id, {}).get("await") == "prod_cat"))
async def add_prod_cat(m: Message):
    st = _admin_state[m.from_user.id]
    st["category_id"] = int(m.text)
    st["await"] = "prod_photo"
    await m.answer("Отправьте фото (или напишите 'нет'):")


@router.message(F.photo & F.from_user.func(lambda u: _admin_state.get(u.id, {}).get("await") == "prod_photo"))
async def add_prod_photo(m: Message):
    st = _admin_state[m.from_user.id]
    st["photo_file_id"] = m.photo[-1].file_id
    await _save_product(m)


@router.message(F.text.lower() == "нет" & F.from_user.func(lambda u: _admin_state.get(u.id, {}).get("await") == "prod_photo"))
async def add_prod_no_photo(m: Message):
    st = _admin_state[m.from_user.id]
    st["photo_file_id"] = None
    await _save_product(m)


async def _save_product(m: Message):
    st = _admin_state[m.from_user.id]
    async with get_sessionmaker()() as session:
        p = Product(
            category_id=st["category_id"],
            name=st["name"],
            description=st["description"],
            price_minor=st["price_minor"],
            stock=st["stock"],
            is_active=True,
            photo_file_id=st.get("photo_file_id"),
        )
        session.add(p)
        await session.commit()
    _admin_state.pop(m.from_user.id, None)
    await m.answer("Товар добавлен.", reply_markup=admin_main_kb())
