from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, LabeledPrice, PreCheckoutQuery
from aiogram.filters import CommandStart, Command
from sqlalchemy.ext.asyncio import AsyncSession
from .database import get_sessionmaker
from .services import (
    ensure_user, list_active_categories, list_products_by_category, get_product, add_to_cart,
    get_cart, set_cart_qty, clear_cart, create_order_from_cart, set_order_payment_status,
)
from .keyboards import main_menu, categories_kb, products_kb, product_actions, cart_kb, checkout_method_kb, back_only
from .config import Settings

router = Router(name="user")


@router.message(CommandStart())
async def on_start(m: Message, bot: Bot, settings: Settings):
    await m.answer(
        f"Привет! Это магазин «{settings.SHOP_TITLE}». Выберите действие:", 
        reply_markup=main_menu()
    )
    async with get_sessionmaker()() as session:
        await ensure_user(session, m.from_user.id, m.from_user.username)


@router.message(F.text == "Каталог")
async def show_catalog(m: Message):
    async with get_sessionmaker()() as session:
        cats = await list_active_categories(session)
    if not cats:
        await m.answer("Категории пока не добавлены.", reply_markup=main_menu())
        return
    await m.answer(
        "Выберите категорию:", 
        reply_markup=categories_kb([(c.id, c.name) for c in cats])
    )


@router.callback_query(F.data.startswith("back:cats"))
async def back_to_cats(cq: CallbackQuery):
    async with get_sessionmaker()() as session:
        cats = await list_active_categories(session)
    await cq.message.edit_text(
        "Выберите категорию:", 
        reply_markup=categories_kb([(c.id, c.name) for c in cats])
    )
    await cq.answer()


@router.callback_query(F.data.startswith("cat:"))
async def open_category(cq: CallbackQuery):
    cid = int(cq.data.split(":")[1])
    async with get_sessionmaker()() as session:
        prods = await list_products_by_category(session, cid)
    if not prods:
        await cq.message.edit_text(
            "В этой категории пока нет товаров.", 
            reply_markup=back_only("back:cats")
        )
        await cq.answer()
        return
    await cq.message.edit_text(
        "Выберите товар:",
        reply_markup=products_kb([(p.id, p.name) for p in prods]),
    )
    await cq.answer()


@router.callback_query(F.data.startswith("prod:"))
async def open_product(cq: CallbackQuery):
    pid = int(cq.data.split(":")[1])
    async with get_sessionmaker()() as session:
        p = await get_product(session, pid)
    if not p or not p.is_active:
        await cq.answer("Товар недоступен", show_alert=True)
        return
    text = f"{p.name}\n\n{p.description}\n\nЦена: {p.price_minor/100:.2f}"
    if p.photo_file_id:
        await cq.message.delete()
        await cq.message.answer_photo(
            photo=p.photo_file_id, caption=text, reply_markup=product_actions(p.id)
        )
    else:
        await cq.message.edit_text(text, reply_markup=product_actions(p.id))
    await cq.answer()


@router.callback_query(F.data.startswith("add:"))
async def add_product_to_cart(cq: CallbackQuery):
    pid = int(cq.data.split(":")[1])
    async with get_sessionmaker()() as session:
        await add_to_cart(session, cq.from_user.id, pid, 1)
    await cq.answer("Добавлено в корзину ✅", show_alert=False)


@router.message(F.text == "🛒 Корзина")
async def open_cart(m: Message):
    async with get_sessionmaker()() as session:
        rows, total = await get_cart(session, m.from_user.id)
    if not rows:
        await m.answer("Корзина пуста.", reply_markup=main_menu())
        return
    items = []
    text_lines = []
    for ci, p in rows:
        items.append((p.id, p.name, ci.qty))
        text_lines.append(f"{p.name} x {ci.qty} = {p.price_minor*ci.qty/100:.2f}")
    text_lines.append(f"\nИтого: {total/100:.2f}")
    await m.answer("\n".join(text_lines), reply_markup=cart_kb(items))


@router.callback_query(F.data.startswith("cart:"))
async def cart_actions(cq: CallbackQuery):
    parts = cq.data.split(":")
    action = parts[1]
    pid = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else None
    async with get_sessionmaker()() as session:
        if action == "inc" and pid:
            current_qty = await _get_qty(session, cq.from_user.id, pid)
            await set_cart_qty(session, cq.from_user.id, pid, current_qty + 1)
        elif action == "dec" and pid:
            current_qty = await _get_qty(session, cq.from_user.id, pid)
            await set_cart_qty(session, cq.from_user.id, pid, current_qty - 1)
        elif action == "del" and pid:
            await set_cart_qty(session, cq.from_user.id, pid, 0)
        elif action == "clear":
            await clear_cart(session, cq.from_user.id)

        rows, total = await get_cart(session, cq.from_user.id)

    if not rows:
        await cq.message.edit_text("Корзина пуста.")
        await cq.answer()
        return

    items = []
    text_lines = []
    for ci, p in rows:
        items.append((p.id, p.name, ci.qty))
        text_lines.append(f"{p.name} x {ci.qty} = {p.price_minor*ci.qty/100:.2f}")
    text_lines.append(f"\nИтого: {total/100:.2f}")
    await cq.message.edit_text("\n".join(text_lines), reply_markup=cart_kb(items))
    await cq.answer()


async def _get_qty(session: AsyncSession, user_id: int, product_id: int) -> int:
    rows, _ = await get_cart(session, user_id)
    for ci, p in rows:
        if p.id == product_id:
            return ci.qty
    return 0


# Checkout
@router.callback_query(F.data == "checkout:start")
async def checkout_start(cq: CallbackQuery, settings: Settings):
    await cq.message.edit_text(
        "Укажите способ доставки и оплату.\n"
        "Сначала выберите доставку, затем оплату.\n"
        "После этого отправьте свой номер телефона в чат.",
        reply_markup=checkout_method_kb(settings.PAYMENTS_ENABLED),
    )
    await cq.answer()


# сохраняем временно выбор в memory-store бота
_user_checkout_state: dict[int, dict] = {}


@router.callback_query(F.data.startswith("delivery:"))
async def pick_delivery(cq: CallbackQuery):
    method = cq.data.split(":")[1]
    st = _user_checkout_state.setdefault(cq.from_user.id, {})
    st["delivery_method"] = method
    await cq.answer("Способ доставки сохранен")


@router.callback_query(F.data.startswith("pay:"))
async def pick_payment(cq: CallbackQuery, settings: Settings):
    method = cq.data.split(":")[1]  # tg / cod
    st = _user_checkout_state.setdefault(cq.from_user.id, {})
    st["payment_method"] = "tg_invoice" if method == "tg" else "cod"
    await cq.answer("Способ оплаты сохранен")

    if method == "tg" and not (settings.PAYMENTS_ENABLED and settings.PAYMENT_PROVIDER_TOKEN):
        await cq.message.answer(
            "Оплата через Telegram отключена. Будет использована оплата при получении."
        )
        st["payment_method"] = "cod"


@router.message(F.text.regexp(r"^\+?\d[\d\-\s]{7,}$"))
async def capture_phone_and_create_order(m: Message, bot: Bot, settings: Settings):
    st = _user_checkout_state.get(m.from_user.id, {})
    if not st.get("delivery_method"):
        await m.answer("Сначала выберите способ доставки (кнопки выше).")
        return
    payment_method = st.get("payment_method", "cod")
    delivery_method = st["delivery_method"]
    phone = m.text.strip()

    address = None
    if delivery_method == "courier":
        await m.answer("Введите адрес доставки одной строкой:")
        _user_checkout_state[m.from_user.id]["_awaiting_address"] = {
            "phone": phone, 
            "payment_method": payment_method
        }
        return

    await _finish_order_flow(m, bot, settings, phone, delivery_method, None, payment_method)


@router.message(F.text & F.from_user.func(lambda u: _user_checkout_state.get(u.id, {}).get("_awaiting_address")))
async def capture_address_and_finish(m: Message, bot: Bot, settings: Settings):
    data = _user_checkout_state[m.from_user.id].pop("_awaiting_address")
    phone = data["phone"]
    payment_method = data["payment_method"]
    await _finish_order_flow(m, bot, settings, phone, "courier", m.text.strip(), payment_method)


async def _finish_order_flow(m: Message, bot: Bot, settings: Settings, phone: str, delivery_method: str, address: str | None, payment_method: str):
    async with get_sessionmaker()() as session:
        order = await create_order_from_cart(
            session,
            user_id=m.from_user.id,
            phone=phone,
            delivery_method=delivery_method,
            address=address,
            payment_method=payment_method,
        )
    if not order:
        await m.answer("Корзина пуста.")
        return

    if payment_method == "tg_invoice" and settings.PAYMENTS_ENABLED and settings.PAYMENT_PROVIDER_TOKEN:
        # Считаем цену
        prices = [LabeledPrice(label=f"Заказ #{order.id}", amount=order.total_minor)]
        await bot.send_invoice(
            chat_id=m.chat.id,
            title=f"{settings.SHOP_TITLE} — заказ #{order.id}",
            description=f"Оплата заказа #{order.id}",
            payload=str(order.id),
            provider_token=settings.PAYMENT_PROVIDER_TOKEN,
            currency=settings.CURRENCY,
            prices=prices,
        )
        await m.answer("Счет на оплату отправлен. После оплаты вы получите подтверждение.")
    else:
        await m.answer(f"Заказ #{order.id} создан. Оплата при получении. Спасибо!")
    _user_checkout_state.pop(m.from_user.id, None)


@router.pre_checkout_query()
async def on_pre_checkout(pcq: PreCheckoutQuery, bot: Bot):
    await bot.answer_pre_checkout_query(pcq.id, ok=True)


@router.message(F.successful_payment)
async def on_successful_payment(m: Message):
    order_id = int(m.successful_payment.invoice_payload)
    async with get_sessionmaker()() as session:
        await set_order_payment_status(session, order_id, "paid")
    await m.answer(f"Оплата получена. Заказ #{order_id} оплачен. Спасибо!")


@router.message(F.text == "ℹ️ Помощь")
async def help_msg(m: Message):
    await m.answer(
        "Вы можете просматривать каталог, добавлять товары в корзину и оформлять заказ.\n"
        "Для оплаты картой используется встроенная система платежей Telegram (если включена)."
    )
