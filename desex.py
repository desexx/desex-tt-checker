#!/usr/bin/env python3

import aiohttp
import asyncio
import itertools
import string
from datetime import datetime
import random
import json

# ================== CONFIG ================== #
DELAY = 1.5
MAX_CONCURRENT = 5

TAG = "desex."

PROXY_FILE = "proxies.txt"

# ---- Discord ---- #
DISCORD_WEBHOOK_ENABLED = True
DISCORD_WEBHOOK_URL = "PUT_DISCORD_WEBHOOK_URL_HERE"

# ---- Telegram ---- #
TELEGRAM_ENABLED = True
TELEGRAM_BOT_TOKEN = "PUT_TELEGRAM_BOT_TOKEN_HERE"
TELEGRAM_CHAT_ID = "PUT_TELEGRAM_CHAT_ID_HERE"

OUTPUT_AVAILABLE = "available.txt"
OUTPUT_TAKEN = "taken.txt"
OUTPUT_ERRORS = "errors.txt"
# ============================================ #

letters = string.ascii_lowercase

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

rate_limited = False
proxies = []
USE_PROXIES = False

# ---------------- ASCII BANNER ---------------- #

def banner():
    print(r"""
██████╗ ███████╗███████╗███████╗██╗  ██╗
██╔══██╗██╔════╝██╔════╝██╔════╝╚██╗██╔╝
██║  ██║█████╗  ███████╗█████╗   ╚███╔╝ 
██║  ██║██╔══╝  ╚════██║██╔══╝   ██╔██╗ 
██████╔╝███████╗███████║███████╗██╔╝ ██╗
╚═════╝ ╚══════╝╚══════╝╚══════╝╚═╝  ╚═╝
                desex.
""")

# ---------------- UTIL ---------------- #

def log(file, text):
    with open(file, "a", encoding="utf-8") as f:
        f.write(text + "\n")

def load_proxies():
    global proxies, USE_PROXIES
    try:
        with open(PROXY_FILE, "r") as f:
            proxies = [line.strip() for line in f if line.strip()]
            if proxies:
                USE_PROXIES = True
                print(f"Loaded {len(proxies)} proxies")
    except FileNotFoundError:
        print("No proxy file found, running without proxies.")

def get_proxy():
    if not USE_PROXIES:
        return None
    return random.choice(proxies)

# ---------------- NOTIFICATIONS ---------------- #

async def send_discord(message):
    if not DISCORD_WEBHOOK_ENABLED or not DISCORD_WEBHOOK_URL:
        return

    payload = {
        "content": message
    }

    async with aiohttp.ClientSession() as session:
        try:
            await session.post(DISCORD_WEBHOOK_URL, json=payload)
        except Exception:
            pass

async def send_telegram(message):
    if not TELEGRAM_ENABLED or not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message
    }

    async with aiohttp.ClientSession() as session:
        try:
            await session.post(url, data=payload)
        except Exception:
            pass

async def notify_all(message):
    await asyncio.gather(
        send_discord(message),
        send_telegram(message)
    )

# ---------------- MAIN LOGIC ---------------- #

async def check_username(session, username, sem):
    global rate_limited

    async with sem:
        await asyncio.sleep(DELAY)
        proxy = get_proxy()

        url = f"https://api.example.com/check?username={username}"  # placeholder

        try:
            async with session.get(url, headers=HEADERS, proxy=proxy) as resp:
                if resp.status == 200:
                    log(OUTPUT_AVAILABLE, username)
                    print(f"[AVAILABLE] {username}")
                    await notify_all(f"✅ AVAILABLE: {username}")

                elif resp.status == 429:
                    rate_limited = True
                    log(OUTPUT_ERRORS, f"RATE LIMITED: {username}")
                    print("[RATE LIMITED]")

                else:
                    log(OUTPUT_TAKEN, username)
                    print(f"[TAKEN] {username}")

        except Exception as e:
            log(OUTPUT_ERRORS, f"{username} | {e}")
            print(f"[ERROR] {username}")

async def main():
    banner()
    load_proxies()

    sem = asyncio.Semaphore(MAX_CONCURRENT)

    usernames = [
        TAG + "".join(p)
        for p in itertools.product(letters, repeat=3)
    ]

    async with aiohttp.ClientSession() as session:
        tasks = [
            check_username(session, username, sem)
            for username in usernames
        ]
        await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())
