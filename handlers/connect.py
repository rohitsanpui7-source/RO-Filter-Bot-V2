from telegram import Update
from telegram.ext import ContextTypes
from database.groups import connect_group
from config import OWNER_ID

async def connect_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    user = update.effective_user
    if chat.type == "private":
        await update.effective_message.reply_text("Run /connect inside the group you want to connect.")
        return
    member = await context.bot.get_chat_member(chat.id, user.id)
    bot_member = await context.bot.get_chat_member(chat.id, context.bot.id)
    if member.status not in ("administrator", "creator") and user.id != OWNER_ID:
        await update.effective_message.reply_text("Only a group administrator can connect this group.")
        return
    if bot_member.status not in ("administrator", "creator"):
        await update.effective_message.reply_text("Please promote me to group administrator first.")
        return
    connect_group(OWNER_ID, chat.id, chat.title or str(chat.id))
    await update.effective_message.reply_text("✅ This group is connected to your RO Filter Bot management panel.")
