import asyncio, json, os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo

BOT_TOKEN = os.environ["BOT_TOKEN"]
WEBAPP_URL = "https://xudoynazarovsherozbekk-lgtm.github.io/legal-english-bot/webapp/"
ADMIN_ID = int(os.getenv("ADMIN_ID") or 0)

bot = Bot(BOT_TOKEN)
dp = Dispatcher()
kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Testni ochish", web_app=WebAppInfo(url=WEBAPP_URL))]], resize_keyboard=True)


@dp.message(CommandStart())
async def start(m: Message):
    await m.answer(
        f"Assalomu alaykum, {m.from_user.first_name}!\n\n"
        "Legal English botga xush kelibsiz.\n"
        "Test - 30 ta savol, natija o'qituvchiga yuboriladi.\n"
        "Mashq - har bir javobdan keyin izoh bilan.\n\n"
        "Boshlash uchun pastdagi 'Testni ochish' tugmasini bosing.",
        reply_markup=kb)


@dp.message(F.web_app_data)
async def result(m: Message):
    d = json.loads(m.web_app_data.data)
    u = m.from_user
    await m.answer(f"Natijangiz qabul qilindi: {d['correct']}/{d['total']} ({d['pct']}%)", reply_markup=kb)
    if ADMIN_ID:
        await bot.send_message(ADMIN_ID, f"Yangi natija\n{u.full_name} (@{u.username or '-'})\n{d['correct']}/{d['total']} - {d['pct']}%")


@dp.message(Command("myid"))
async def myid(m: Message):
    await m.answer(f"Sizning ID: {m.from_user.id}")


if __name__ == "__main__":
    asyncio.run(dp.start_polling(bot))
