from typing import Optional, Sequence
from sqlalchemy import select, update, delete, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from .models import User, Category, Product, CartItem, Order, OrderItem


# Users
async def ensure_user(session: AsyncSession, user_id: int, username: Optional[str]):
    u = await session.get(User, user_id)
    if not u:
        u = User(id=user_id, username=username)
        session.add(u)
        await session.commit()
    return u


# Catalog
async def list_active_categories(session: AsyncSession) -> Sequence[Category]:
    res = await session.execute(
        select(Category).where(Category.is_active == True).order_by(Category.name)
    )
    return res.scalars().all()


async def list_products_by_category(session: AsyncSession, category_id: int) -> Sequence[Product]:
    res = await session.execute(
        select(Product).where(
            Product.category_id == category_id, 
            Product.is_active == True
        ).order_by(Product.name)
    )
    return res.scalars().all()


async def get_product(session: AsyncSession, product_id: int) -> Optional[Product]:
    return await session.get(Product, product_id)


# Cart
async def get_cart(session: AsyncSession, user_id: int):
    q = (
        select(CartItem, Product)
        .join(Product, Product.id == CartItem.product_id)
        .where(CartItem.user_id == user_id)
    )
    res = await session.execute(q)
    rows = res.all()
    total = sum(p.price_minor * ci.qty for ci, p in rows)
    return rows, total


async def add_to_cart(session: AsyncSession, user_id: int, product_id: int, qty: int = 1):
    try:
        session.add(CartItem(user_id=user_id, product_id=product_id, qty=qty))
        await session.commit()
    except IntegrityError:
        await session.rollback()
        await session.execute(
            update(CartItem)
            .where(CartItem.user_id == user_id, CartItem.product_id == product_id)
            .values(qty=CartItem.qty + qty)
        )
        await session.commit()


async def set_cart_qty(session: AsyncSession, user_id: int, product_id: int, qty: int):
    if qty <= 0:
        await session.execute(
            delete(CartItem).where(
                CartItem.user_id == user_id, 
                CartItem.product_id == product_id
            )
        )
    else:
        await session.execute(
            update(CartItem)
            .where(CartItem.user_id == user_id, CartItem.product_id == product_id)
            .values(qty=qty)
        )
    await session.commit()


async def clear_cart(session: AsyncSession, user_id: int):
    await session.execute(delete(CartItem).where(CartItem.user_id == user_id))
    await session.commit()


# Orders
async def create_order_from_cart(
    session: AsyncSession,
    user_id: int,
    phone: str,
    delivery_method: str,
    address: Optional[str],
    payment_method: str,
) -> Optional[Order]:
    rows, total = await get_cart(session, user_id)
    if not rows:
        return None

    order = Order(
        user_id=user_id,
        status="new",
        payment_method=payment_method,
        payment_status="pending",
        total_minor=total,
        phone=phone,
        delivery_method=delivery_method,
        address=address,
    )
    session.add(order)
    await session.flush()

    for ci, p in rows:
        session.add(
            OrderItem(
                order_id=order.id,
                product_id=p.id,
                name=p.name,
                price_minor=p.price_minor,
                qty=ci.qty,
            )
        )
        # уменьшить остаток
        await session.execute(
            update(Product)
            .where(Product.id == p.id)
            .values(stock=func.greatest(p.stock - ci.qty, 0))
        )

    await clear_cart(session, user_id)
    await session.commit()
    return order


async def set_order_status(session: AsyncSession, order_id: int, status: str):
    await session.execute(
        update(Order).where(Order.id == order_id).values(status=status)
    )
    await session.commit()


async def set_order_payment_status(session: AsyncSession, order_id: int, payment_status: str):
    await session.execute(
        update(Order).where(Order.id == order_id).values(payment_status=payment_status)
    )
    await session.commit()


async def list_orders(session: AsyncSession, limit: int = 20):
    res = await session.execute(
        select(Order).order_by(Order.created_at.desc()).limit(limit)
    )
    return res.scalars().all()
