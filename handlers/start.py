from telegram import Update
from telegram.ext import ContextTypes
from utils.keyboards import home_keyboard
async def start(update:Update,context:ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text('Welcome to RO Filter Bot V2! 👋\n\nCreate and manage group filters from this private chat. Use /builder for guided creation, /connections to manage groups and /help for commands.',reply_markup=home_keyboard())
