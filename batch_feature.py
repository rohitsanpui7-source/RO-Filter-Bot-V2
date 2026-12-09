"""Batch upload and delivery support for RO File Bot.

Commands:
  /batch Season 1  -> start collecting files
  /done             -> save the batch and generate one deep link
  /cancel           -> discard an unfinished batch

The batch is stored in MongoDB as Telegram file_id records. It does not
download or re-upload the media to the hosting server.
"""
import logging
from datetime import datetime, timezone
from html import escape

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from handlers import (
    db, cfg, is_admin, file_id_from_message, make_code,
    check_join, send_file, schedule_delete,
    start as original_start, upload_file as original_upload_file,
    batch as original_batch, cancel as original_cancel,
)

log = logging.getLogger(__name__)
MAX_BATCH_FILES = 50


async def batch_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id, context):
        return
    title = " ".join(context.args).strip() if context.args else "My Batch"
    context.user_data["active_batch"] = {"title": title[:100], "items": []}
    await update.message.reply_text(
        f"📦 <b>BATCH UPLOAD STARTED</b>\n\n"
        f"Name: <b>{escape(title[:100])}</b>\n\n"
        "Now send your files one by one. When finished, send /done.\n"
        f"Maximum: {MAX_BATCH_FILES} files.\n\n"
        "Send /cancel to discard this batch.",
        parse_mode=ParseMode.HTML,
    )


async def batch_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    active = context.user_data.get("active_batch")
    if not active:
        return await original_upload_file(update, context)

    if not is_admin(update.effective_user.id, context):
        return
    message = update.message
    fid, typ, default_name = file_id_from_message(message)
    if not fid:
        await message.reply_text("Please send a supported file: video, document, audio, photo, animation or voice.")
        return

    if len(active["items"]) >= MAX_BATCH_FILES:
        await message.reply_text(f"Batch limit reached ({MAX_BATCH_FILES} files). Send /done to save it.")
        return

    name = default_name
    if message.document:
        name = message.document.file_name or default_name
    elif message.video:
        name = message.video.file_name or default_name
    elif message.audio:
        name = message.audio.file_name or default_name

    active["items"].append({
        "file_id": fid,
        "file_type": typ,
        "name": name,
        "caption": message.caption_html or "",
    })
    await message.reply_text(
        f"✅ Added: <b>{escape(name)}</b>\n"
        f"📦 Files in this batch: <b>{len(active['items'])}/{MAX_BATCH_FILES}</b>\n\n"
        "Send the next file or /done.",
        parse_mode=ParseMode.HTML,
    )


async def done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id, context):
        return
    active = context.user_data.get("active_batch")
    if not active:
        await update.message.reply_text("No active batch. Start one with /batch Season 1.")
        return
    if not active["items"]:
        await update.message.reply_text("Your batch is empty. Send files first, or use /cancel.")
        return

    code = make_code(10)
    record = {
        "code": code,
        "title": active["title"],
        "items": active["items"],
        "file_count": len(active["items"]),
        "created_by": update.effective_user.id,
        "created_at": datetime.now(timezone.utc),
    }
    try:
        db(context).db.batches.insert_one(record)
    except Exception:
        log.exception("Could not save batch")
        await update.message.reply_text("❌ Could not save the batch. Your upload session is still open; try /done again.")
        return

    context.user_data.pop("active_batch", None)
    me = await context.bot.get_me()
    link = f"https://t.me/{me.username}?start=batch_{code}"
    await update.message.reply_text(
        f"🎉 <b>BATCH SAVED SUCCESSFULLY</b>\n\n"
        f"📁 Name: <b>{escape(record['title'])}</b>\n"
        f"📦 Files: <b>{record['file_count']}</b>\n\n"
        f"🔗 <code>{link}</code>\n\n"
        "Share this ONE link. It sends all files in order.",
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔗 Open Batch Link", url=link)]]),
    )


async def batch_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.pop("active_batch", None) is not None:
        await update.message.reply_text("🗑️ Unfinished batch cancelled. No batch link was created.")
        return
    await original_cancel(update, context)


async def deliver_batch(update: Update, context: ContextTypes.DEFAULT_TYPE, code: str):
    uid = update.effective_user.id
    d = db(context)

    if not await check_join(update, context, uid):
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 Join Channel", url=cfg(context).FORCE_JOIN_URL)],
            [InlineKeyboardButton("♻️ I've Joined — Verify", callback_data=f"verifybatch:{code}")],
        ])
        await update.message.reply_text(
            "🔒 <b>JOIN REQUIRED</b>\n\nJoin our updates channel first, then tap Verify.",
            parse_mode=ParseMode.HTML, reply_markup=keyboard,
        )
        return

    batch_doc = d.db.batches.find_one({"code": code})
    if not batch_doc:
        await update.message.reply_text("❌ This batch link is invalid or unavailable.")
        return

    # One batch link consumes one daily download, regardless of its file count.
    if not d.can_download(uid, cfg(context).FREE_DAILY_LIMIT):
        used = d.downloads_used(uid)
        await update.message.reply_text(
            f"🚫 <b>DAILY FREE LIMIT REACHED</b>\n\n"
            f"You've used {used}/{cfg(context).FREE_DAILY_LIMIT} free downloads today.\n\n"
            f"💎 Contact {cfg(context).PREMIUM_CONTACT} for Premium access.",
            parse_mode=ParseMode.HTML,
        )
        return

    items = batch_doc.get("items") or []
    if not items:
        await update.message.reply_text("❌ This batch contains no files.")
        return

    delivered = 0
    failed = 0
    for index, item in enumerate(items, start=1):
        try:
            # Prefix each caption with the position in the batch.
            outgoing = dict(item)
            outgoing["caption"] = item.get("caption") or f"📁 {escape(item.get('name', 'File'))}"
            sent = await send_file(context, uid, outgoing)
            schedule_delete(context, uid, sent.message_id, cfg(context).DELETE_AFTER_SECONDS)
            delivered += 1
        except Exception:
            failed += 1
            log.exception("Batch delivery failed at item %s (batch %s)", index, code)

    if delivered:
        d.count_download(uid)
    await update.message.reply_text(
        f"📦 <b>{escape(batch_doc.get('title', 'Your batch'))}</b>\n\n"
        f"✅ Sent: {delivered}/{len(items)} files\n"
        f"⚠️ Failed: {failed}\n\n"
        f"Each delivered file will be deleted after {cfg(context).DELETE_AFTER_SECONDS} seconds. Save them in time.",
        parse_mode=ParseMode.HTML,
    )


async def batch_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.args and context.args[0].startswith("batch_"):
        await deliver_batch(update, context, context.args[0][6:])
        return
    await original_start(update, context)


async def batch_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query and query.data and query.data.startswith("verifybatch:"):
        await query.answer()
        code = query.data.split(":", 1)[1]
        if not await check_join(update, context, query.from_user.id):
            await query.answer("You haven't joined the channel yet.", show_alert=True)
            return
        await query.edit_message_text("✅ Membership verified. Sending your batch…")
        class FakeUpdate:
            effective_user = query.from_user
            message = query.message
        await deliver_batch(FakeUpdate(), context, code)
        return
    # Delegate all existing menu and individual-file callback behavior.
    from handlers import callback as original_callback
    await original_callback(update, context)
