from __future__ import annotations
import asyncio, json, os, time
from pathlib import Path
import aiosqlite
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message
from dotenv import load_dotenv
from drop_engine import choose_skin

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN", "")
DB_PATH = os.getenv("DATABASE_PATH", "data/bot.sqlite3")
DROP_EVERY = max(1, int(os.getenv("DROP_EVERY_MESSAGES", "25")))
COOLDOWN = max(0, int(os.getenv("DROP_COOLDOWN_SECONDS", "3600")))
BASE_DIR = Path(__file__).resolve().parent
def find_catalog() -> Path:
    # BotHost may use a working directory different from the script directory.
    candidates = [
        BASE_DIR / "data" / "skins.json",
        Path.cwd() / "data" / "skins.json",
        BASE_DIR.parent / "data" / "skins.json",
        BASE_DIR / "skins.json",
        Path.cwd() / "skins.json",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    checked = ", ".join(str(p) for p in candidates)
    raise RuntimeError(
        "Skin catalog not found. Expected data/skins.json beside bot.py. "
        f"Checked: {checked}. Make sure BotHost deploys the repository data folder."
    )

CATALOG = find_catalog()

async def init_db():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript("""
        CREATE TABLE IF NOT EXISTS activity(chat_id INTEGER, user_id INTEGER, messages INTEGER DEFAULT 0, PRIMARY KEY(chat_id,user_id));
        CREATE TABLE IF NOT EXISTS drops(id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, user_id INTEGER, skin_id TEXT, skin_name TEXT, price_gold INTEGER, created_at INTEGER);
        CREATE TABLE IF NOT EXISTS chat_state(chat_id INTEGER PRIMARY KEY, message_count INTEGER DEFAULT 0, last_drop INTEGER DEFAULT 0);
        """)
        await db.commit()

async def load_catalog():
    if not CATALOG.exists():
        raise RuntimeError(f"Skin catalog not found: {CATALOG}. Upload the data/skins.json file and preserve the data/ folder structure.")
    try:
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Cannot read skin catalog: {exc}") from exc
    if not isinstance(data, list) or not data:
        raise RuntimeError("Skin catalog must be a non-empty JSON list")
    seen = set()
    for item in data:
        if not isinstance(item, dict):
            raise RuntimeError("Every catalog entry must be an object")
        item_id = str(item.get("id", ""))
        if not item_id or item_id in seen:
            raise RuntimeError(f"Missing or duplicate skin id: {item_id!r}")
        seen.add(item_id)
        if item.get("item_type") not in {"weapon_skin", "knife_skin", "glove_skin"}:
            raise RuntimeError(f"Unsupported item type for skin {item_id}")
        price = int(item.get("price_gold", 0))
        if not 1 <= price <= 50000:
            raise RuntimeError(f"Skin {item_id} has an invalid GOLD price")
    return data

async def on_message(message: Message):
    if not message.chat or not message.from_user or message.from_user.is_bot: return
    now=int(time.time()); chat_id=message.chat.id; user_id=message.from_user.id
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO activity(chat_id,user_id,messages) VALUES(?,?,1) ON CONFLICT(chat_id,user_id) DO UPDATE SET messages=messages+1",(chat_id,user_id))
        await db.execute("INSERT OR IGNORE INTO chat_state(chat_id) VALUES(?)",(chat_id,))
        await db.execute("UPDATE chat_state SET message_count=message_count+1 WHERE chat_id=?",(chat_id,))
        cur=await db.execute("SELECT message_count,last_drop FROM chat_state WHERE chat_id=?",(chat_id,)); count,last_drop=await cur.fetchone()
        await db.commit()
    if count % DROP_EVERY != 0 or now-last_drop < COOLDOWN: return
    skin=choose_skin(await load_catalog())
    if not skin: return
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE chat_state SET last_drop=? WHERE chat_id=?",(now,chat_id))
        await db.execute("INSERT INTO drops(chat_id,user_id,skin_id,skin_name,price_gold,created_at) VALUES(?,?,?,?,?,?)",(chat_id,user_id,str(skin.get("id", "")),skin.get("name","Без названия"),int(skin["price_gold"]),now))
        await db.commit()
    await message.answer(f"🎁 ДРОП! {message.from_user.full_name} получает:\n{skin.get('name','Скин')}\nРедкость: {skin.get('rarity','—')}\nЦена: {int(skin['price_gold']):,} GOLD".replace(","," "))

async def stats(message: Message):
    if not message.from_user: return
    async with aiosqlite.connect(DB_PATH) as db:
        cur=await db.execute("SELECT messages FROM activity WHERE chat_id=? AND user_id=?",(message.chat.id,message.from_user.id)); row=await cur.fetchone()
    await message.answer(f"📊 Твоя активность: {row[0] if row else 0} сообщений в этом чате.")

async def main():
    if not TOKEN:
        raise RuntimeError("Set BOT_TOKEN in .env")
    await init_db()
    catalog = await load_catalog()
    print(f"Loaded {len(catalog)} skins from {CATALOG}")
    bot = Bot(TOKEN)
    dp = Dispatcher()
    dp.message.register(stats, Command("стата"))
    dp.message.register(on_message, F.chat.type.in_({"group", "supergroup"}))

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__": asyncio.run(main())
