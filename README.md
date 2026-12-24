# Tokyonix Skin Drop Bot

Telegram group bot that tracks message activity and awards a skin drop at configurable message intervals.

## Setup

1. Install Python 3.11+.
2. Copy `.env.example` to `.env` and set `BOT_TOKEN`.
3. Install dependencies: `pip install -r requirements.txt`.
4. The reviewed 120-item catalog is already in `data/skins.json`.
5. Run: `python bot.py`.

Add the bot to the group and disable Telegram privacy mode in BotFather so it can count ordinary group messages. The bot does not need administrator rights to read messages when privacy mode is disabled.

## Catalog

- 80 weapon skins, 25 knife skins, 15 glove skins.
- Rarity distribution: 10 Common, 15 Uncommon, 25 Rare, 30 Epic, 25 Legendary, 15 Arcane.
- Every catalog entry is enabled in the source catalog and priced from 1 through 50,000 GOLD.
- The catalog is a static snapshot; it does not connect to or modify the TOKYONIX CASINO database.

## Drop rules

- Only weapon, knife, and glove skins are eligible.
- Items priced above 50,000 GOLD are excluded.
- Each item's relative weight is reduced by both rarity and price:
  `rarity_multiplier / (1 + price_gold / 2500) ** 2.2`.
- On the final 120-item catalog, the most expensive skin's calculated chance in a single draw is approximately 0.00064% (well below 1%). This is a relative probability for the current catalog and formula, not a guarantee over a fixed number of drops.
- Configure message interval and cooldown with `DROP_EVERY_MESSAGES` and `DROP_COOLDOWN_SECONDS`.

## Important

The current bot posts the winner and item details as text. It stores message activity and awarded items in SQLite. Set a real Telegram bot token in the hosting environment; never commit `.env` or the token.
