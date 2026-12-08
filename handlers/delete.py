from telegram import Update
from telegram.ext import ContextTypes
from database.filters import delete_filter,delete_all
from config import OWNER_ID
async def delete_command(update:Update,context:ContextTypes.DEFAULT_TYPE):
    chat=update.effective_chat; user=update.effective_user; msg=update.effective_message
    if not context.args: await msg.reply_text('Usage: /del <keyword> or /delall'); return
    if chat.type=='private':
        if user.id!=OWNER_ID: await msg.reply_text('Owner-only private management.'); return
        await msg.reply_text('Run /del inside the target group to avoid accidental deletion.'); return
    member=await context.bot.get_chat_member(chat.id,user.id)
    if member.status not in ('administrator','creator'): await msg.reply_text('Only group administrators can delete filters.'); return
    target=' '.join(context.args)
    if target.casefold()=='all': count=delete_all(chat.id); await msg.reply_text(f'🗑 Deleted {count} filters.')
    else: await msg.reply_text('Deleted.' if delete_filter(chat.id,target) else 'Filter not found.')
