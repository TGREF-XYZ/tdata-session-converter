#!/usr/bin/env python3
"""
tgconvert — convert Telegram accounts between tdata and session+json formats.

tdata            : the portable folder used by Telegram Desktop
session+json     : a Telethon .session file plus a .json with the API credentials
                   (api_id, api_hash, phone) — the layout most automation tools expect

Built on opentele (https://github.com/thedemons/opentele). MIT licensed.

Usage:
    tgconvert tdata2session  <tdata_dir>   [--out account]
    tgconvert session2tdata  <account.session> [--tdata tdata_out]

Examples:
    # tdata folder -> account.session + account.json
    tgconvert tdata2session ./tdata --out account

    # account.session (+ account.json if present) -> ./tdata_out folder
    tgconvert session2tdata account.session --tdata tdata_out

Notes:
    * Conversions reuse the existing authorization key, so no login or code is
      needed. opentele may briefly connect to Telegram to validate the session.
    * Treat these files like passwords: anyone holding them controls the account.
"""

import argparse
import asyncio
import json
import os
import sys

try:
    from opentele.td import TDesktop
    from opentele.tl import TelegramClient
    from opentele.api import API, UseCurrentSession
except ImportError:
    sys.exit(
        "opentele is not installed. Run:\n"
        "    pip install -r requirements.txt\n"
        "or: pip install opentele"
    )


async def tdata_to_session(tdata_dir: str, out_prefix: str) -> None:
    if not os.path.isdir(tdata_dir):
        sys.exit(f"tdata folder not found: {tdata_dir}")

    tdesk = TDesktop(tdata_dir)
    if not tdesk.isLoaded():
        sys.exit(f"No accounts found inside {tdata_dir} (is it a valid tdata folder?)")

    session_path = f"{out_prefix}.session"
    json_path = f"{out_prefix}.json"

    # UseCurrentSession keeps the existing auth key — no new login.
    client = await tdesk.ToTelethon(session=session_path, flag=UseCurrentSession)
    await client.connect()
    me = await client.get_me()
    await client.disconnect()

    # Emit both key conventions: api_id/api_hash (Telethon docs) and
    # app_id/app_hash (the naming most Telegram-account tools and sellers use).
    meta = {
        "api_id": client.api_id,
        "api_hash": client.api_hash,
        "app_id": client.api_id,
        "app_hash": client.api_hash,
        "phone": getattr(me, "phone", None),
        "user_id": getattr(me, "id", None),
        "username": getattr(me, "username", None),
    }
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    print(f"OK  wrote {session_path}")
    print(f"OK  wrote {json_path}")


async def session_to_tdata(session_path: str, tdata_out: str) -> None:
    if not os.path.isfile(session_path):
        sys.exit(f"session file not found: {session_path}")

    # If a sibling .json holds the API credentials, reuse them so the resulting
    # tdata keeps the account's original app_id/app_hash. Accept both the
    # app_id/app_hash convention (common in account tooling) and api_id/api_hash.
    # Fall back to a generated Telegram Desktop API otherwise.
    json_path = os.path.splitext(session_path)[0] + ".json"
    api = API.TelegramDesktop.Generate()
    if os.path.isfile(json_path):
        with open(json_path, encoding="utf-8") as f:
            meta = json.load(f)
        app_id = meta.get("app_id") or meta.get("api_id")
        app_hash = meta.get("app_hash") or meta.get("api_hash")
        if app_id and app_hash:
            api.api_id = int(app_id)
            api.api_hash = str(app_hash)

    client = TelegramClient(session_path, api=api)
    await client.connect()
    if not await client.is_user_authorized():
        await client.disconnect()
        sys.exit("session is not authorized — cannot convert a logged-out session.")

    tdesk = await client.ToTDesktop(flag=UseCurrentSession)
    await client.disconnect()

    os.makedirs(tdata_out, exist_ok=True)
    tdesk.SaveTData(tdata_out)
    print(f"OK  wrote tdata folder: {tdata_out}")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="tgconvert",
        description="Convert Telegram accounts between tdata and session+json.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("tdata2session", help="tdata folder -> .session + .json")
    p1.add_argument("tdata_dir", help="path to the tdata folder")
    p1.add_argument("--out", default="account", help="output prefix (default: account)")

    p2 = sub.add_parser("session2tdata", help=".session (+ .json) -> tdata folder")
    p2.add_argument("session", help="path to the .session file")
    p2.add_argument("--tdata", default="tdata_out", help="output folder (default: tdata_out)")

    args = parser.parse_args()

    if args.cmd == "tdata2session":
        asyncio.run(tdata_to_session(args.tdata_dir, args.out))
    elif args.cmd == "session2tdata":
        asyncio.run(session_to_tdata(args.session, args.tdata))


if __name__ == "__main__":
    main()
