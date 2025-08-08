from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.types import InlineKeyboardButton, KeyboardButton


def main_menu():
    kb = ReplyKeyboardBuilder()
    kb.add(KeyboardButton(text="Каталог"))
    kb.add(KeyboardButton(text="🛒 Корзина"))
    kb.add(KeyboardButton(text="ℹ️ Помощь"))
    kb.adjust(2, 1)
    return kb.as_markup(resize_keyboard=True)


def categories_kb(cats: list[tuple[int, str]]):
    kb = InlineKeyboardBuilder()
    for cid, name in cats:
        kb.add(InlineKeyboardButton(text=name, callback_data=f"cat:{cid}"))
    kb.adjust(2)
    return kb.as_markup()


def products_kb(products: list[tuple[int, str]]):
    kb = InlineKeyboardBuilder()
    for pid, name in products:
        kb.add(InlineKeyboardButton(text=name, callback_data=f"prod:{pid}"))
    kb.add(InlineKeyboardButton(text="⬅️ Назад", callback_data="back:cats"))
    kb.adjust(2)
    return kb.as_markup()


def product_actions(pid: int):
    kb = InlineKeyboardBuilder()
    kb.add(InlineKeyboardButton(text="Добавить в корзину", callback_data=f"add:{pid}"))
    kb.add(InlineKeyboardButton(text="⬅️ К товарам", callback_data=f"back:prods:{pid}"))
    kb.adjust(1)
    return kb.as_markup()


def cart_kb(items: list[tuple[int, str, int]]):  # (pid, name, qty)
    kb = InlineKeyboardBuilder()
    for pid, name, qty in items:
        kb.row(
            InlineKeyboardButton(text=f"➖", callback_data=f"cart:dec:{pid}"),
            InlineKeyboardButton(text=f"{name} x {qty}", callback_data="noop"),
            InlineKeyboardButton(text=f"➕", callback_data=f"cart:inc:{pid}"),
            InlineKeyboardButton(text=f"✖", callback_data=f"cart:del:{pid}"),
        )
    kb.row(InlineKeyboardButton(text="🧹 Очистить", callback_data="cart:clear"))
    kb.row(InlineKeyboardButton(text="Оформить заказ", callback_data="checkout:start"))
    return kb.as_markup()


def checkout_method_kb(payments_enabled: bool):
    kb = InlineKeyboardBuilder()
    kb.add(InlineKeyboardButton(text="Самовывоз", callback_data="delivery:pickup"))
    kb.add(InlineKeyboardButton(text="Курьер", callback_data="delivery:courier"))
    kb.adjust(2)
    if payments_enabled:
        kb.row(InlineKeyboardButton(text="Оплатить картой в Telegram", callback_data="pay:tg"))
    kb.row(InlineKeyboardButton(text="Оплата при получении", callback_data="pay:cod"))
    return kb.as_markup()


def back_only(data: str = "back:main"):
    kb = InlineKeyboardBuilder()
    kb.add(InlineKeyboardButton(text="⬅️ Назад", callback_data=data))
    return kb.as_markup()


def admin_main_kb():
    kb = InlineKeyboardBuilder()
    kb.button(text="Категории", callback_data="admin:cats")
    kb.button(text="Товары", callback_data="admin:prods")
    kb.button(text="Заказы", callback_data="admin:orders")
    kb.button(text="Добавить категорию", callback_data="admin:add_cat")
    kb.button(text="Добавить товар", callback_data="admin:add_prod")
    kb.adjust(2, 2, 1)
    return kb.as_markup()
