import asyncio, base64, hashlib, json, os
import aiohttp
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
    [KeyboardButton(text="Natijalar", web_app=WebAppInfo(url=WEBAPP_URL + "results/"))],
], resize_keyboard=True)

# Natijalar GitHub'dagi "data" branchidagi results.json fayliga saqlanadi
GH_TOKEN = os.getenv("GITHUB_TOKEN")
REPO = os.getenv("GITHUB_REPOSITORY")
API = f"https://api.github.com/repos/{REPO}"
HDR = {"Authorization": f"Bearer {GH_TOKEN}", "Accept": "application/vnd.github+json"}
data = {"u": {}}
data_sha = None
save_lock = asyncio.Lock()


async def load_data():
    global data, data_sha
    if not GH_TOKEN:
        return
    async with aiohttp.ClientSession(headers=HDR) as s:
        r = await s.get(f"{API}/contents/results.json?ref=data")
        if r.status == 200:
            j = await r.json()
            data = json.loads(base64.b64decode(j["content"]))
            data_sha = j["sha"]
            return
        r = await s.get(f"{API}/git/ref/heads/data")
        if r.status == 404:
            main = await (await s.get(f"{API}/git/ref/heads/main")).json()
            await s.post(f"{API}/git/refs", json={"ref": "refs/heads/data", "sha": main["object"]["sha"]})


async def save_data():
    global data_sha
    if not GH_TOKEN:
        return
    async with save_lock:
        body = {"message": "natijalar", "branch": "data",
                "content": base64.b64encode(json.dumps(data, ensure_ascii=False).encode()).decode()}
        if data_sha:
            body["sha"] = data_sha
        async with aiohttp.ClientSession(headers=HDR) as s:
            r = await s.put(f"{API}/contents/results.json", json=body)
            if r.status in (200, 201):
                data_sha = (await r.json())["content"]["sha"]
            else:
                print("save failed", r.status, await r.text())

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

    uid = hashlib.sha256(str(m.from_user.id).encode()).hexdigest()[:12]
    kind = d.get("k") or "t"
    act = "Test" if kind == "t" else f"{'Reading' if kind == 'r' else 'Interaktiv'}: {d.get('rt', '')}"
    u = data["u"].setdefault(uid, {"r": {}})
    u["n"], u["g"] = name, g
    u["r"][act] = [d["c"], d["t"]]
    try:
        await save_data()
    except Exception as e:
        print("save error", e)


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


async def main():
    try:
        await load_data()
    except Exception as e:
        print("load error", e)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
