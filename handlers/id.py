from telegram import Update
from telegram.ext import ContextTypes

async def id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat = update.effective_chat
    await update.effective_message.reply_text(
        f"Your user ID: {user.id if user else 'unknown'}\n"
        f"Current chat ID: {chat.id if chat else 'unknown'}\n"
        f"Chat title: {getattr(chat, 'title', None) or 'Private chat'}"
    )
