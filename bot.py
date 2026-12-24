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
CATALOG = Path("data/skins.json")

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
    if not CATALOG.exists(): return []
    try:
        data=json.loads(CATALOG.read_text(encoding="utf-8"))
        return data if isinstance(data,list) else []
    except (OSError,json.JSONDecodeError): return []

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
    await message.answer(f"🎁 ДРОП! {message.from_user.full_name} получает:\\n<b>{skin.get('name','Скин')}</b>\\nРедкость: {skin.get('rarity','—')}\\nЦена: {int(skin['price_gold']):,} GOLD".replace(","," "))

async def stats(message: Message):
    if not message.from_user: return
    async with aiosqlite.connect(DB_PATH) as db:
        cur=await db.execute("SELECT messages FROM activity WHERE chat_id=? AND user_id=?",(message.chat.id,message.from_user.id)); row=await cur.fetchone()
    await message.answer(f"📊 Твоя активность: {row[0] if row else 0} сообщений в этом чате.")

async def main():
    if not TOKEN: raise RuntimeError("Set BOT_TOKEN in .env")
    await init_db()
    bot=Bot(TOKEN); dp=Dispatcher()
    dp.message.register(stats,Command("стата"))
    dp.message.register(on_message,F.chat.type.in_({"group","supergroup"}))
    await dp.start_polling(bot)

if __name__ == "__main__": asyncio.run(main())
