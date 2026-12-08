from telegram import Update
from telegram.ext import ContextTypes
from database.statistics import top_filters,total_filters,total_uses
async def stats_command(update:Update,context:ContextTypes.DEFAULT_TYPE):
    chat=update.effective_chat
    if chat.type=='private': await update.effective_message.reply_text('Run /stats inside a connected group.'); return
    top=top_filters(chat.id); lines=[f'📊 Statistics — {chat.title or "this group"}',f'Total filters: {total_filters(chat.id)}',f'Total uses: {total_uses(chat.id)}','','Most-used filters:']
    lines.extend([f"{i}. {x['keyword']} — {x.get('uses',0)} uses" for i,x in enumerate(top,1)])
    await update.effective_message.reply_text('\n'.join(lines))
