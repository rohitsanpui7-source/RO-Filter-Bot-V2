# RO Filter Bot V2 — repaired release

A MongoDB-backed Telegram filter bot with private-chat central management and per-group filter storage. It implements the publicly documented core workflow of BetterFilterBot-style filters; it is an independent implementation, not the original bot or its private source code.

## Included features
- Unlimited-by-design MongoDB filters (subject to MongoDB plan/storage limits).
- Private-chat guided filter builder: keyword → response → all connected groups or one selected group.
- Private `/add <keyword>` then send response, `/add <keyword> <text>`, or reply to a message with `/add <keyword>`.
- Group `/add` and `/filter`; `/view` and `/filters`; `/del` and `/delall`; `/stats`.
- Connections: `/connect`, `/connections`, `/disconnect`; callback switching in the private panel.
- Filter replies can be text or supported Telegram media: photo, video, animation, document, audio, voice, sticker, video note, contact, location.
- Keyword matching in text and media captions; longest matching keyword wins.
- Text HTML formatting, `{first}`, `{mention}`, `{chat}` placeholders, and inline URL buttons using `[Button label](buttonurl:https://example.com)` syntax.
- Filter migration `/migrate SOURCE DESTINATION copy|move`.
- Interactive group permission toggles.
- Persistent MongoDB deletion queue; `/autodelete on [seconds]` deletes bot command messages and filter replies, default delay 300 seconds; `/autodelete off` disables both.
- Graceful duplicate filter updates, indexes, logging and environment-based secrets.

## Setup (Windows / FadeHost / other Python host)
1. Extract the ZIP.
2. Create a `.env` file from `.env.example` and fill `BOT_TOKEN`, `OWNER_ID`, `MONGODB_URI`. Do not upload `.env` to GitHub.
3. Install Python 3.10+ and run `pip install -r requirements.txt`.
4. Start with `python main.py` (or configure the host start command as `python main.py`).

## Telegram setup — important for public groups
1. In @BotFather use `/setjoingroups` → Enable.
2. Use `/setprivacy` → Disable for this bot, then remove and re-add the bot to groups if Telegram does not refresh the permission. This lets it receive ordinary messages for keyword matching.
3. Promote the bot to administrator in every group where you want it to manage filters. Allow sending messages, deleting messages (needed for auto-delete), and reading messages.
4. In each group run `/connect`. The owner then opens the bot DM and runs `/connections`.
5. In the bot DM run `/builder`, send a keyword, send the response, then choose all connected groups or a specific group.
6. Test in a private test group before adding it to public communities.

## Commands
`/start`, `/help`, `/builder`, `/add`, `/filter`, `/view`, `/filters`, `/del`, `/delall`, `/stats`, `/connect`, `/connections`, `/disconnect`, `/migrate`, `/permissions`, `/autodelete`, `/id`, `/cancel`.

## Automatic deletion
Default behavior: bot command messages and filter replies are queued for deletion after 300 seconds. Use `/autodelete on 300` to set the delay (10–86400 seconds) or `/autodelete off` to disable. Telegram may reject deletion due to missing admin rights or platform limits; those jobs are removed rather than retried forever.

## Hosting / reliability notes
- Use exactly one running polling instance per bot token. Multiple instances cause Telegram `Conflict` errors.
- Free hosts may sleep, restart or stop containers; a free hosting plan cannot guarantee 24/7 uptime.
- MongoDB Atlas network access must allow the host's outbound IP (or a suitable network rule). Keep credentials private.
- Bot API cannot send every possible Telegram service message or preserve every feature of a third-party bot. This release supports URL buttons via `buttonurl:` syntax, but does not implement alert buttons or full third-party markdown parser parity.
- The current migration command performs copy/move immediately after validating that both groups are connected; back up MongoDB before using `move`.

## Troubleshooting
- Bot ignores group keywords: disable privacy mode in BotFather, re-add bot, confirm admin status, and ensure messages are not sent by bots.
- Bot cannot delete messages: promote it with Delete Messages permission.
- MongoDB connection fails: verify URI, password URL-encoding, Atlas network access and database user permissions.
- `Conflict: terminated by other getUpdates request`: stop duplicate bot instances.

This project is provided as source code. It has been syntax-checked, but it still requires a live Telegram token, MongoDB connection and real group testing before production use.
