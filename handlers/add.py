from telegram import Update,InlineKeyboardButton,InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.filters import save_filter
from database.groups import list_connections
from services.media import extract_payload
from config import OWNER_ID

async def add_command(update:Update,context:ContextTypes.DEFAULT_TYPE):
    msg=update.effective_message; user=update.effective_user; chat=update.effective_chat
    if not msg or not user:return
    if chat.type=='private' and user.id!=OWNER_ID:
        await msg.reply_text('Private filter management is owner-only.'); return
    if msg.reply_to_message:
        if not context.args: await msg.reply_text('Reply to a response with /add <keyword>.'); return
        keyword=' '.join(context.args).strip(); payload=extract_payload(msg.reply_to_message)
        if not payload: await msg.reply_text('Unsupported replied message type.'); return
    elif len(context.args)>=2:
        keyword=context.args[0].strip(); payload={'type':'text','text':' '.join(context.args[1:])}
    elif chat.type=='private' and len(context.args)==1:
        context.user_data['pending_keyword']=context.args[0].strip(); context.user_data['wizard']={'step':'payload','keyword':context.args[0].strip()}
        await msg.reply_text('Send the response message now (text or supported media).'); return
    else:
        await msg.reply_text('Usage: /add <keyword> <response> or reply to a message with /add <keyword>. In private chat use /builder for guided setup.'); return
    if chat.type=='private':
        context.user_data['pending_keyword']=keyword; context.user_data['pending_payload']=payload
        groups=list_connections(OWNER_ID)
        if not groups: await msg.reply_text('No groups connected. Add bot as admin, then run /connect in each group.'); return
        kb=InlineKeyboardMarkup([[InlineKeyboardButton('🌐 All connected groups',callback_data='target:all')],[InlineKeyboardButton('🎯 Select groups',callback_data='target:select')]])
        await msg.reply_text(f"Filter '{keyword}' ready. Choose target groups:",reply_markup=kb); return
    member=await context.bot.get_chat_member(chat.id,user.id)
    if member.status not in ('administrator','creator'): await msg.reply_text('Only group administrators can add filters.'); return
    save_filter(chat.id,keyword,payload,user.id)
    await msg.reply_text(f"✅ Filter '{keyword}' saved.")
