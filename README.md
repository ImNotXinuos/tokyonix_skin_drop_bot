# Tokyonix Skin Drop Bot

Telegram group bot that tracks message activity and awards a skin drop at configurable message intervals.

## Setup

1. Install Python 3.11+.
2. Copy `.env.example` to `.env` and set `BOT_TOKEN`.
3. Install dependencies: `pip install -r requirements.txt`.
4. Create `data/skins.json` using the format in `data/skins.example.json`.
5. Run: `python bot.py`.

Add the bot to the group and disable Telegram privacy mode in BotFather so it can count ordinary group messages. The bot does not need administrator rights to read messages when privacy mode is disabled.

## Drop rules

- Only weapon, knife, and glove skins are eligible.
- Items priced above 50,000 GOLD are excluded.
- Selection uses weighted random choice: higher rarity and higher price both reduce an item's relative weight.
- Configure message interval and cooldown with `DROP_EVERY_MESSAGES` and `DROP_COOLDOWN_SECONDS`.

The included catalog is only a format example, not the finalized 120-skin collection. Populate `data/skins.json` with the reviewed catalog before launch. The bot never imports or modifies the TOKYONIX CASINO database.
