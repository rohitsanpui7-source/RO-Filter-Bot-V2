from telegram import Update
from telegram.ext import ContextTypes
from config import OWNER_ID
from database.groups import list_connections
from database.filters import copy_filters
async def migrate_command(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id!=OWNER_ID: await update.effective_message.reply_text('Owner-only command.'); return
    if len(context.args)!=3 or context.args[2].lower() not in ('copy','move'):
        await update.effective_message.reply_text('Usage: /migrate <source_chat_id> <destination_chat_id> <copy|move>'); return
    src,dst=int(context.args[0]),int(context.args[1]); mode=context.args[2].lower(); ids={int(x['chat_id']) for x in list_connections(OWNER_ID)}
    if src not in ids or dst not in ids: await update.effective_message.reply_text('Both source and destination must be connected.'); return
    if src==dst: await update.effective_message.reply_text('Source and destination must be different.'); return
    count=copy_filters(src,dst,OWNER_ID,move=(mode=='move'))
    await update.effective_message.reply_text(f"✅ {mode.title()} completed: {count} filters processed.")
