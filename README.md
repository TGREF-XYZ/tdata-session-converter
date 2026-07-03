<p align="center">
  <img src="https://raw.githubusercontent.com/TGREF-XYZ/tdata-session-converter/main/convert.svg" alt="Convert Telegram accounts between tdata and session+json" width="760">
</p>

<h1 align="center">tdata ⇄ session+json converter</h1>

<p align="center">
  A tiny command-line tool to convert Telegram accounts between the
  <b>tdata</b> folder (Telegram Desktop) and the <b>session+json</b> format
  (Telethon / Pyrogram automation) — both ways, no re-login.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#usage">Usage</a> ·
  <a href="#formats">Formats</a> ·
  <a href="https://accs.tg">accs.tg</a>
</p>

---

## Why

Telegram accounts ship in two common shapes:

- **`tdata`** — the portable folder Telegram Desktop reads. Drop it in and you're logged in, no phone number, no code.
- **`session+json`** — a Telethon `.session` file (SQLite) plus a `.json` holding `api_id`, `api_hash`, and phone. This is what automation scripts (Telethon, Pyrogram) expect.

You often have one and need the other. `tgconvert` moves between them in a single command, reusing the account's existing authorization key — so there's **no login and no verification code**.

## Install

```bash
git clone https://github.com/TGREF-XYZ/tdata-session-converter
cd tdata-session-converter
pip install -r requirements.txt
```

Requires Python 3.8+. Built on [opentele](https://github.com/thedemons/opentele).

> **Install fails on `tgcrypto`?** On Python 3.12+ the `tgcrypto` dependency has no
> prebuilt wheel and needs a C compiler. Use the maintained drop-in fork instead —
> it ships wheels for modern Python and installs under the same `tgcrypto` module name:
> ```bash
> pip install --no-deps opentele telethon pyqt5
> pip install TgCrypto-pyrofork
> ```

## Usage

**tdata → session+json**

```bash
python tgconvert.py tdata2session ./tdata --out account
# → account.session   (Telethon session)
# → account.json      (api_id, api_hash, phone, user_id, username)
```

**session+json → tdata**

```bash
python tgconvert.py session2tdata account.session --tdata tdata_out
# → tdata_out/         (drop into Telegram Desktop)
```

If an `account.json` sits next to `account.session`, its credentials are reused — both the `app_id` / `app_hash` naming used by most account tools and the `api_id` / `api_hash` naming are accepted. Otherwise a generic Telegram Desktop API is generated so the folder still opens on Desktop.

## Using the result in Telethon

```python
import json
from telethon import TelegramClient

meta = json.load(open("account.json"))
client = TelegramClient("account", meta["api_id"], meta["api_hash"])

async def main():
    await client.connect()
    print(await client.get_me())

client.loop.run_until_complete(main())
```

## Formats

| | tdata | session+json |
| --- | --- | --- |
| **Used by** | Telegram Desktop | Telethon, Pyrogram, custom scripts |
| **Shape** | folder of encrypted files | `.session` (SQLite) + `.json` metadata |
| **Login** | drop-in, instant | programmatic |
| **Phone needed** | no | no |

More background: [What is tdata?](https://accs.tg/en/telegram-tdata) · [What is session+json?](https://accs.tg/en/telegram-session-json) · [tdata vs session+json](https://accs.tg/en/telegram-tdata-vs-session-json)

## Notes & safety

- Conversions may briefly connect to Telegram to validate the session; nothing is posted or changed on the account.
- `.session`, `.json`, and `tdata` files **are** the account — anyone with them has full access. Keep them private; they're git-ignored here by default.
- Use only on accounts you own or are authorized to manage.

## About

Maintained by **[accs.tg](https://accs.tg)** — buy Telegram accounts in tdata and session+json formats, with instant email delivery and a [REST API](https://accs.tg/api). Need accounts in bulk? [Browse the catalog](https://accs.tg/services).

MIT licensed. Contributions welcome.
