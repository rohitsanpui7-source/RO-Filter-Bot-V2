from telegram import Update,InlineKeyboardButton,InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.filters import list_filters
from database.groups import list_connections
from config import OWNER_ID
async def view_command(update:Update,context:ContextTypes.DEFAULT_TYPE):
    chat=update.effective_chat; user=update.effective_user
    if chat.type=='private':
        if user.id!=OWNER_ID: await update.effective_message.reply_text('Owner-only private management.'); return
        groups=list_connections(OWNER_ID)
        if not groups: await update.effective_message.reply_text('No connected groups.'); return
        lines=['📋 Filters by connected group:']
        for g in groups:
            docs=list_filters(g['chat_id'],limit=100)
            lines.append(f"\n{g.get('title',g['chat_id'])} ({len(docs)} filters)")
            lines.extend([f"• {d['keyword']} [{d['payload']['type']}] — {d.get('uses',0)} uses" for d in docs[:30]])
        await update.effective_message.reply_text('\n'.join(lines)[:4000]); return
    docs=list_filters(chat.id,limit=100)
    if not docs: await update.effective_message.reply_text('No filters saved in this group.'); return
    lines=[f"Filters in {chat.title or 'this group'} ({len(docs)} shown):"]
    lines.extend([f"• {d['keyword']} [{d['payload']['type']}] — {d.get('uses',0)} uses" for d in docs])
    await update.effective_message.reply_text('\n'.join(lines)[:4000])
