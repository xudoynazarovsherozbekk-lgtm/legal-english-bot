import asyncio, json, os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo

BOT_TOKEN = os.environ["BOT_TOKEN"]
WEBAPP_URL = "https://xudoynazarovsherozbekk-lgtm.github.io/legal-english-bot/webapp/"
ADMIN_ID = int(os.getenv("ADMIN_ID") or 0)

bot = Bot(BOT_TOKEN)
dp = Dispatcher()
kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="Testni ochish", web_app=WebAppInfo(url=WEBAPP_URL))],
    [KeyboardButton(text="Interaktiv topshiriqlar", web_app=WebAppInfo(url=WEBAPP_URL + "interactive/"))],
], resize_keyboard=True)

# guruh -> {"msg": xabar id, "rows": {user_id: (familiya ism, natija)}}
groups = {}


def group_text(key):
    info = groups[key]
    rows = sorted(info["rows"].values())
    lines = [f"{k}. {name} - {res}" for k, (name, res) in enumerate(rows, 1)]
    return f"Guruh: {info['g']}\n{info['label']}\nIshlaganlar: {len(rows)} ta\n\n" + "\n".join(lines)


async def send_group(g, new=False):
    text = group_text(g)
    info = groups[g]
    if info["msg"] and not new:
        try:
            await bot.edit_message_text(text, chat_id=ADMIN_ID, message_id=info["msg"])
            return
        except Exception:
            pass
    m = await bot.send_message(ADMIN_ID, text)
    info["msg"] = m.message_id


@dp.message(CommandStart())
async def start(m: Message):
    await m.answer(
        f"Assalomu alaykum, {m.from_user.first_name}!\n\n"
        "Legal English botga xush kelibsiz.\n"
        "Test - 30 ta savol, natija o'qituvchiga avtomatik yuboriladi.\n"
        "Mashq - har bir javobdan keyin izoh bilan.\n"
        "Reading - matnni o'qib, savollarga javob berasiz.\n"
        "Interaktiv topshiriqlar - moslashtirish, bo'sh joy, True/False, gap tuzish.\n\n"
        "Boshlash uchun pastdagi tugmalardan birini bosing.",
        reply_markup=kb)


@dp.message(F.web_app_data)
async def result(m: Message):
    d = json.loads(m.web_app_data.data)
    name = f"{d['s']} {d['n']}".strip()
    g = d["g"].strip().upper().replace(" ", "")
    res = f"{d['c']}/{d['t']} ({d['p']}%)"

    text = f"Natijangiz qabul qilindi va o'qituvchiga yuborildi.\n\n{name}, {g}\nNatija: {res}"
    if d.get("w"):
        text += "\n\nXato javoblar:\n" + "\n".join(f"- {q}\n  To'g'ri javob: {a}" for q, a in d["w"])
    await m.answer(text[:4000], reply_markup=kb)

    if ADMIN_ID:
        kind = d.get("k")
        label = f"Reading: {d.get('rt', '')}" if kind == "r" else f"Interaktiv: {d.get('rt', '')}" if kind == "i" else "Test"
        key = f"{g} | {label}"
        groups.setdefault(key, {"msg": None, "rows": {}, "g": g, "label": label})["rows"][m.from_user.id] = (name, res)
        await send_group(key)


@dp.message(Command("natijalar"))
async def all_results(m: Message):
    if m.from_user.id != ADMIN_ID:
        return
    if not groups:
        return await m.answer("Hali natijalar yo'q.")
    for g in sorted(groups):
        await send_group(g, new=True)


@dp.message(Command("myid"))
async def myid(m: Message):
    await m.answer(f"Sizning ID: {m.from_user.id}")


if __name__ == "__main__":
    asyncio.run(dp.start_polling(bot))
