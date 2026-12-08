from telegram import Update,InlineKeyboardButton,InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.groups import list_connections,disconnect_group,set_active
from config import OWNER_ID
async def connections_command(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id!=OWNER_ID: await update.effective_message.reply_text('Owner-only command.'); return
    groups=list_connections(OWNER_ID)
    if not groups: await update.effective_message.reply_text('No connected groups. Add bot as admin and run /connect in each group.'); return
    rows=[]
    for g in groups:
        title=g.get('title',str(g['chat_id']))
        rows.append([InlineKeyboardButton(('🟢 ' if g.get('active') else '⚪ ')+title[:38],callback_data=f"switch:{g['chat_id']}")])
        rows.append([InlineKeyboardButton('Disconnect '+title[:25],callback_data=f"disconnect:{g['chat_id']}")])
    await update.effective_message.reply_text('Connected groups — tap a group to make it active:',reply_markup=InlineKeyboardMarkup(rows))
async def connection_callback(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer(); action,raw=q.data.split(':',1); cid=int(raw)
    if q.from_user.id!=OWNER_ID: await q.answer('Not authorized',show_alert=True); return
    ok=set_active(OWNER_ID,cid) if action=='switch' else disconnect_group(OWNER_ID,cid)
    await q.edit_message_text('Active group switched.' if action=='switch' and ok else 'Group disconnected.' if ok else 'Group not found.')
