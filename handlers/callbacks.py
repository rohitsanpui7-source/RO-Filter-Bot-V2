from telegram import Update,InlineKeyboardButton,InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import OWNER_ID
from database.groups import list_connections
from database.filters import save_filter

async def callback_router(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; data=q.data or ''
    if q.from_user.id!=OWNER_ID:
        await q.answer('Not authorized',show_alert=True); return
    await q.answer()
    if data.startswith('home:'):
        action=data.split(':',1)[1]
        cmds={'add':'Use /builder to create a filter in this private chat.','view':'Use /view to browse filters.','stats':'Use /stats in a group.','connections':'Use /connections to manage connected groups.','builder':'Use /builder to create a filter step by step.','help':'Use /help for the complete command list.'}
        await q.message.reply_text(cmds.get(action,'Unknown action.')); return
    if data in ('target:all','target:select'):
        keyword=context.user_data.get('pending_keyword'); payload=context.user_data.get('pending_payload')
        if not keyword or not payload: await q.edit_message_text('Your filter session expired. Start /builder again.'); return
        groups=list_connections(OWNER_ID)
        if not groups: await q.edit_message_text('No connected groups. Add the bot to groups as admin and run /connect there.'); return
        if data=='target:select':
            rows=[[InlineKeyboardButton(g.get('title',str(g['chat_id']))[:35],callback_data=f"targetgroup:{g['chat_id']}")] for g in groups]
            rows.append([InlineKeyboardButton('Cancel',callback_data='targetcancel')])
            await q.edit_message_text('Select one group:',reply_markup=InlineKeyboardMarkup(rows)); return
        targets=groups
    elif data.startswith('targetgroup:'):
        keyword=context.user_data.get('pending_keyword'); payload=context.user_data.get('pending_payload')
        if not keyword or not payload: await q.edit_message_text('Session expired.'); return
        targets=[{'chat_id':int(data.split(':',1)[1])}]
    elif data=='targetcancel':
        context.user_data.pop('pending_keyword',None); context.user_data.pop('pending_payload',None); await q.edit_message_text('Cancelled.'); return
    elif data.startswith('builder:'):
        await q.edit_message_text('Use /builder to start the guided filter creator.'); return
    else: return
    keyword=context.user_data.get('pending_keyword'); payload=context.user_data.get('pending_payload'); saved=0; updated=0
    for g in targets:
        existed=False
        from database.filters import get_filter
        existed=get_filter(g['chat_id'],keyword) is not None
        save_filter(g['chat_id'],keyword,payload,q.from_user.id,shared=True)
        saved+=1; updated+=int(existed)
    context.user_data.pop('pending_keyword',None); context.user_data.pop('pending_payload',None)
    await q.edit_message_text(f"✅ Filter '{keyword}' saved in {saved} group(s).\nUpdated existing filters: {updated}.")
