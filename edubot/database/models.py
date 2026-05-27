from datetime import datetime, date
from database.db import get_db


async def get_or_create_user(telegram_id: int, username: str = None, full_name: str = None):
    db = await get_db()
    cursor = await db.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
    user = await cursor.fetchone()
    if user:
        await db.close()
        return dict(user)
    await db.execute(
        "INSERT INTO users (telegram_id, username, full_name) VALUES (?, ?, ?)",
        (telegram_id, username, full_name),
    )
    await db.commit()
    cursor = await db.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
    user = await cursor.fetchone()
    await db.close()
    return dict(user)


async def update_user(telegram_id: int, **kwargs):
    db = await get_db()
    sets = ", ".join(f"{k} = ?" for k in kwargs)
    values = list(kwargs.values()) + [telegram_id]
    await db.execute(f"UPDATE users SET {sets} WHERE telegram_id = ?", values)
    await db.commit()
    await db.close()


async def check_daily_limit(telegram_id: int) -> bool:
    from config import FREE_DAILY_LIMIT
    db = await get_db()
    cursor = await db.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
    user = await cursor.fetchone()
    await db.close()
    if not user:
        return True
    user = dict(user)
    if user["is_subscribed"]:
        if user["subscription_expiry"]:
            expiry = datetime.strptime(user["subscription_expiry"], "%Y-%m-%d %H:%M:%S")
            if expiry > datetime.now():
                return True
            await update_user(telegram_id, is_subscribed=0, subscription_expiry=None)
    today = date.today().isoformat()
    if user["last_usage_date"] != today:
        await update_user(telegram_id, daily_usage_count=0, last_usage_date=today)
        return True
    return user["daily_usage_count"] < FREE_DAILY_LIMIT


async def increment_usage(telegram_id: int, feature: str):
    db = await get_db()
    today = date.today().isoformat()
    cursor = await db.execute("SELECT id FROM users WHERE telegram_id = ?", (telegram_id,))
    user = await cursor.fetchone()
    if user:
        user_id = user["id"]
        await db.execute(
            "UPDATE users SET daily_usage_count = daily_usage_count + 1, last_usage_date = ? WHERE telegram_id = ?",
            (today, telegram_id),
        )
        await db.execute(
            "INSERT INTO usage_logs (user_id, feature_used) VALUES (?, ?)",
            (user_id, feature),
        )
        await db.commit()
    await db.close()


async def get_usage_remaining(telegram_id: int) -> int:
    from config import FREE_DAILY_LIMIT
    db = await get_db()
    cursor = await db.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
    user = await cursor.fetchone()
    await db.close()
    if not user:
        return FREE_DAILY_LIMIT
    user = dict(user)
    if user["is_subscribed"]:
        if user["subscription_expiry"]:
            expiry = datetime.strptime(user["subscription_expiry"], "%Y-%m-%d %H:%M:%S")
            if expiry > datetime.now():
                return -1
    today = date.today().isoformat()
    if user["last_usage_date"] != today:
        return FREE_DAILY_LIMIT
    return max(0, FREE_DAILY_LIMIT - user["daily_usage_count"])


async def is_subscribed(telegram_id: int) -> bool:
    db = await get_db()
    cursor = await db.execute("SELECT is_subscribed, subscription_expiry FROM users WHERE telegram_id = ?", (telegram_id,))
    user = await cursor.fetchone()
    await db.close()
    if not user:
        return False
    user = dict(user)
    if not user["is_subscribed"]:
        return False
    if user["subscription_expiry"]:
        expiry = datetime.strptime(user["subscription_expiry"], "%Y-%m-%d %H:%M:%S")
        if expiry <= datetime.now():
            await update_user(telegram_id, is_subscribed=0, subscription_expiry=None)
            return False
    return True


async def add_subscription(telegram_id: int, days: int):
    from datetime import timedelta
    db = await get_db()
    cursor = await db.execute("SELECT subscription_expiry FROM users WHERE telegram_id = ?", (telegram_id,))
    user = await cursor.fetchone()
    if user and user["subscription_expiry"]:
        try:
            current = datetime.strptime(user["subscription_expiry"], "%Y-%m-%d %H:%M:%S")
        except (ValueError, TypeError):
            current = datetime.now()
    else:
        current = datetime.now()
    new_expiry = current + timedelta(days=days)
    await db.execute(
        "UPDATE users SET is_subscribed = 1, subscription_expiry = ? WHERE telegram_id = ?",
        (new_expiry.strftime("%Y-%m-%d %H:%M:%S"), telegram_id),
    )
    await db.commit()
    await db.close()
