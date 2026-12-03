
import os
import json
import asyncio
import random
import time
from pathlib import Path

import aiohttp
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

# ==========================================
# PODESAVANJA
# ==========================================

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
KICK_CLIENT_ID = os.getenv("KICK_CLIENT_ID")
KICK_CLIENT_SECRET = os.getenv("KICK_CLIENT_SECRET")

KICK_SLUG = "nema_na_cemu_official"
KICK_LINK = "https://kick.com/Nema_Na_Cemu_Official"

DISCORD_CHANNEL_NAME = os.getenv("DISCORD_CHANNEL_NAME", "kick-live")
CHECK_INTERVAL = 60

STATE_FILE = Path("state.json")
LIVE_QUEUE_FILE = Path("live_queue.json")
END_QUEUE_FILE = Path("end_queue.json")

# ==========================================
# 30 LIVE UVODA
# ==========================================

LIVE_OPENERS = [
    "🚨 ŠEF je upravo upalio strim! Mile, ustaj, počinje cirkus!",
    "🔴 ŠEF je LIVE! Mile je rekao da neće gledati, a već sedi u prvom redu.",
    "📢 Vanredno stanje! ŠEF je na Kicku, Mile traži daljinski.",
    "🔥 ŠEF je krenuo uživo! Mile, skloni kokice, ovo je ozbiljno.",
    "🎬 Program počinje! ŠEF je pred kamerama, Mile pred nervnim slomom.",
    "🚨 ŠEF je LIVE! Mile je upravo pitao da li se ovo prenosi i na televiziji.",
    "🔴 Upaljen je Kick! ŠEF je stigao, Mile još traži razlog da se žali.",
    "📡 Signal je uspostavljen! ŠEF je uživo, Mile proverava da li ima publike.",
    "🎤 ŠEF preuzeo program! Mile kaže da je on ovo prvi predvideo.",
    "🔥 Kreće akcija! ŠEF je LIVE, Mile već piše izveštaj koji niko nije tražio.",
    "🚨 ŠEF je pred publikom! Mile se pravi da je tehnička podrška.",
    "🔴 Uključite se! ŠEF je LIVE, a Mile tvrdi da je on direktor produkcije.",
    "📢 Pažnja, pažnja! ŠEF je krenuo, Mile je izgubio kontrolu nad situacijom.",
    "🎥 Kamere rade! ŠEF je uživo, Mile se nada da neće biti prozvan.",
    "🔥 Nema čekanja! ŠEF je LIVE, Mile već traži pauzu.",
    "🚀 ŠEF poleteo na Kick! Mile ostao na zemlji sa svojim komentarima.",
    "🔴 Direktan prenos! ŠEF je tu, Mile je tu negde... verovatno.",
    "📣 Narode, ŠEF je LIVE! Mile je upravo izjavio da je sve ovo njegova ideja.",
    "🎮 Počinje predstava! ŠEF je za mikrofonom, Mile za izgovorima.",
    "🚨 ŠEF je upalio strim! Mile kaže da je ovo trebalo ranije da se desi.",
    "🔥 Kick se zagreva! ŠEF je LIVE, Mile traži mesto u špici.",
    "📡 Stiže signal sa glavne komande! ŠEF je uživo, Mile se javlja iz podruma.",
    "🔴 ŠEF je na programu! Mile je spremio komentar, ali nije spremio pamet.",
    "🎬 Večerašnji program počinje! ŠEF vodi, Mile dobio ulogu statiste.",
    "🚨 ŠEF je LIVE! Mile se kune da je on zaslužan za gledanost.",
    "🔥 Počinje novo izdanje! ŠEF je pred vama, Mile iza zavese.",
    "📢 Prekidamo tišinu! ŠEF je uživo, Mile je opet nešto zabrljao.",
    "🔴 ŠEF se uključio! Mile je već poslao tri poruke i nijedna nema smisla.",
    "🎤 Mikrofon je otvoren! ŠEF je LIVE, Mile neka pazi šta priča.",
    "🚀 Krećemo! ŠEF je na Kicku, Mile je spreman da se pravi važan."
]

LIVE_MILE_LINES = [
    "Mile kaže da je on glavni. Pustili smo ga da se ne nervira.",
    "Mile je obećao da će biti ozbiljan. Obećanje nije dugo trajalo.",
    "Mile tvrdi da je sve organizovao. Mi znamo istinu.",
    "Mile je pitao da li može da dobije platu. Prvo neka pronađe posao.",
    "Mile kaže da ima plan. To nas najviše plaši.",
    "Mile je zadužen za atmosferu. Zato smo zabrinuti.",
    "Mile se javio iz kontrole leta. Niko mu nije dao dozvolu za poletanje.",
    "Mile je rekao da će ćutati. Ovo moramo da zabeležimo kao istorijski događaj.",
    "Mile je spremio stručni komentar. Šteta što ga niko nije tražio.",
    "Mile poručuje da je legenda. ŠEF još nije potvrdio tu informaciju."
]

LIVE_ANNOUNCEMENTS = [
    f"{opener}\n\n💬 {mile}\n\n🔴 Gledaj ŠEFA: {KICK_LINK}\n🔞 18+ | Igraj odgovorno."
    for opener in LIVE_OPENERS
    for mile in LIVE_MILE_LINES
]

# ==========================================
# 15 ODJAVNIH UVODA
# ==========================================

END_OPENERS = [
    "⚫ ŠEF je završio strim! Zavese se spuštaju, Mile ostaje da pokupi kablove.",
    "🎬 Kraj prenosa! ŠEF se odjavljuje, a Mile tek sada počinje da priča.",
    "📴 Strim je završen! Mikrofon je ugašen, ali Mile i dalje ne ćuti.",
    "🔚 ŠEF je završio za večeras! Publika može da odmori, Mile ne može.",
    "🌙 Laku noć od ŠEFA! Mile kaže da je ovo bio njegov najbolji nastup.",
    "🎤 Poslednji pozdrav! ŠEF napušta studio, Mile proverava da li je ostao u kadru.",
    "📺 Program je završen! Mile traži reprizu, jer nije razumeo prvi put.",
    "🚪 ŠEF je zatvorio strim! Mile je ostao unutra, izgleda da nema ključ.",
    "🛑 Kraj programa! ŠEF odmara, Mile zakazuje sastanak sam sa sobom.",
    "🌑 Svetla se gase! ŠEF je završio, Mile tek sada dobija ideje.",
    "🎞️ Odjavna špica! ŠEF je odradio svoje, Mile se potpisuje kao producent.",
    "📡 Signal je ugašen! Mile još proverava da li ga neko čuje.",
    "🏁 Gotovo za večeras! ŠEF je završio, Mile tvrdi da je pobedio u raspravi.",
    "🔕 Tišina na kanalu! ŠEF se odmara, Mile je konačno ostao bez komentara.",
    "👋 ŠEF se odjavljuje! Hvala svima koji su bili tu, Mile se zahvaljuje sebi."
]

# ==========================================
# 10 MILETOVIH ODJAVNIH PROZIVKI
# ==========================================

END_MILE_LINES = [
    "Mile kaže da je on zaslužan za uspeh večeri. Neka mu bude, danas mu je rođendan.",
    "Mile je tražio da se njegovo ime pojavi na odjavnoj špici. Odbijeno.",
    "Mile tvrdi da je sve vreme bio koncentrisan. Snimak kaže drugačije.",
    "Mile je pitao kada počinje njegov strim. Rekli smo mu da prvo nauči da uključi mikrofon.",
    "Mile je obećao da će sutra biti bolji. I juče je to obećao.",
    "Mile je upravo ocenio večerašnji program. Njegova ocena nije ušla u zapisnik.",
    "Mile poručuje da je imao važnu ulogu. Važnu za koga, to još istražujemo.",
    "Mile je hteo poslednju reč. Kolega mu je ugasio mikrofon.",
    "Mile već sprema analizu večeri. Nadamo se da će je završiti do sledećeg strima.",
    "Mile kaže da bez njega ovo ne bi bilo isto. Slažemo se, bilo bi mnogo mirnije."
]

# 15 x 10 = 150 različitih odjavnih poruka.
END_ANNOUNCEMENTS = [
    f"{opener}\n\n💬 {mile}\n\n👋 Vidimo se na sledećem strimu!"
    for opener in END_OPENERS
    for mile in END_MILE_LINES
]

# ==========================================
# REDOSLED PORUKA - BEZ PONAVLJANJA
# ==========================================

def get_next_message(messages, queue_file):
    queue = []

    if queue_file.exists():
        try:
            queue = json.loads(
                queue_file.read_text(encoding="utf-8")
            )
        except Exception:
            queue = []

    valid_indexes = set(range(len(messages)))

    queue = [
        index for index in queue
        if isinstance(index, int) and index in valid_indexes
    ]

    if not queue:
        queue = list(range(len(messages)))
        random.shuffle(queue)

    selected_index = queue.pop(0)

    queue_file.write_text(
        json.dumps(queue),
        encoding="utf-8"
    )

    return messages[selected_index]


def get_live_message():
    return get_next_message(
        LIVE_ANNOUNCEMENTS,
        LIVE_QUEUE_FILE
    )


def get_end_message():
    return get_next_message(
        END_ANNOUNCEMENTS,
        END_QUEUE_FILE
    )

# ==========================================
# DISCORD
# ==========================================

intents = discord.Intents.default()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

session = None
access_token = None
token_expiry = 0
monitor_task = None


def load_state():
    if not STATE_FILE.exists():
        return {"is_live": False}

    try:
        return json.loads(
            STATE_FILE.read_text(encoding="utf-8")
        )
    except Exception:
        return {"is_live": False}


def save_state(is_live):
    STATE_FILE.write_text(
        json.dumps({"is_live": is_live}),
        encoding="utf-8"
    )


def get_discord_channel():
    return discord.utils.get(
        bot.get_all_channels(),
        name=DISCORD_CHANNEL_NAME
    )


async def send_live_announcement():
    channel = get_discord_channel()

    if channel is None:
        print(
            f"Discord kanal #{DISCORD_CHANNEL_NAME} nije pronađen."
        )
        return False

    await channel.send(get_live_message())
    return True


async def send_end_announcement():
    channel = get_discord_channel()

    if channel is None:
        print(
            f"Discord kanal #{DISCORD_CHANNEL_NAME} nije pronađen."
        )
        return False

    await channel.send(get_end_message())
    return True

# ==========================================
# KICK API
# ==========================================

async def get_kick_token():
    global access_token, token_expiry

    if access_token and time.time() < token_expiry:
        return access_token

    url = "https://id.kick.com/oauth/token"

    data = {
        "client_id": KICK_CLIENT_ID,
        "client_secret": KICK_CLIENT_SECRET,
        "grant_type": "client_credentials"
    }

    async with session.post(url, data=data) as response:
        if response.status != 200:
            error = await response.text()
            raise RuntimeError(
                f"Kick token greška {response.status}: {error}"
            )

        result = await response.json()

    access_token = result["access_token"]

    token_expiry = (
        time.time()
        + int(result.get("expires_in", 3600))
        - 120
    )

    return access_token


async def check_kick_status():
    token = await get_kick_token()

    url = "https://api.kick.com/public/v1/channels"

    headers = {
        "Authorization": f"Bearer {token}",
        "Client-Id": KICK_CLIENT_ID
    }

    params = {
        "slug": KICK_SLUG
    }

    async with session.get(
        url,
        headers=headers,
        params=params
    ) as response:

        if response.status != 200:
            error = await response.text()
            raise RuntimeError(
                f"Kick API greška {response.status}: {error}"
            )

        result = await response.json()

    channels = result.get("data", [])

    if not channels:
        raise RuntimeError(
            "Kick kanal nije pronađen. Proveri KICK_SLUG."
        )

    stream = channels[0].get("stream") or {}

    return bool(stream.get("is_live", False))

# ==========================================
# PRAĆENJE STRIMA
# ==========================================

async def monitor_kick():
    await bot.wait_until_ready()

    print("Miletov Kolega prati Kick kanal.")
    print(f"Kick kanal: {KICK_LINK}")
    print(f"LIVE najava: {len(LIVE_ANNOUNCEMENTS)}")
    print(f"Odjavne poruke: {len(END_ANNOUNCEMENTS)}")

    while not bot.is_closed():
        try:
            is_live = await check_kick_status()
            previous_state = load_state()["is_live"]

            if is_live and not previous_state:
                print("ŠEF je LIVE!")

                sent = await send_live_announcement()

                if sent:
                    save_state(True)

            elif not is_live and previous_state:
                print("ŠEF je završio strim.")

                sent = await send_end_announcement()

                if sent:
                    save_state(False)

        except Exception as error:
            print(f"Greška pri proveri Kick statusa: {error}")

        await asyncio.sleep(CHECK_INTERVAL)

# ==========================================
# DOGAĐAJI BOTA
# ==========================================

@bot.event
async def on_ready():
    global session, monitor_task

    print(f"Bot je povezan kao {bot.user}")

    if session is None or session.closed:
        session = aiohttp.ClientSession()

    if monitor_task is None or monitor_task.done():
        monitor_task = asyncio.create_task(
            monitor_kick()
        )


@bot.event
async def on_disconnect():
    print("Discord veza je prekinuta. Pokušavam ponovo...")


# ==========================================
# POKRETANJE
# ==========================================

async def main():
    global session

    if not all([
        DISCORD_TOKEN,
        KICK_CLIENT_ID,
        KICK_CLIENT_SECRET
    ]):
        raise RuntimeError(
            "Nedostaju DISCORD_TOKEN, KICK_CLIENT_ID ili KICK_CLIENT_SECRET."
        )

    async with aiohttp.ClientSession() as http_session:
        session = http_session
        await bot.start(DISCORD_TOKEN)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Miletov Kolega je zaustavljen.")

