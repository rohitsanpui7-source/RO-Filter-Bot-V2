from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import OWNER_ID

async def builder_command(update:Update, context:ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type!='private' or update.effective_user.id!=OWNER_ID:
        await update.effective_message.reply_text('Open /builder in the bot private chat as the owner.'); return
    context.user_data['wizard']={'step':'keyword'}
    await update.effective_message.reply_text('🧰 Filter builder\n\nSend the trigger keyword (example: hello). Send /cancel to stop.')

async def wizard_message(update:Update, context:ContextTypes.DEFAULT_TYPE):
    state=context.user_data.get('wizard')
    if not state or update.effective_chat.type!='private' or update.effective_user.id!=OWNER_ID: return False
    msg=update.effective_message
    if msg.text and msg.text.startswith('/cancel'):
        context.user_data.pop('wizard',None); await msg.reply_text('Builder cancelled.'); return True
    if state['step']=='keyword':
        keyword=(msg.text or '').strip()
        if not keyword or len(keyword)>64: await msg.reply_text('Send a text keyword up to 64 characters.'); return True
        state['keyword']=keyword; state['step']='payload'
        await msg.reply_text('Now send the filter response: text, photo, video, document, audio, voice, sticker, animation or another supported Telegram message.'); return True
    if state['step']=='payload':
        from services.media import extract_payload
        payload=extract_payload(msg)
        if not payload: await msg.reply_text('That message type is not supported. Send text or supported media.'); return True
        context.user_data['pending_keyword']=state['keyword']; context.user_data['pending_payload']=payload
        context.user_data.pop('wizard',None)
        kb=InlineKeyboardMarkup([[InlineKeyboardButton('🌐 All connected groups',callback_data='target:all')],[InlineKeyboardButton('🎯 Select groups',callback_data='target:select')]])
        await msg.reply_text(f"Filter '{state['keyword']}' ready. Where should it be saved?",reply_markup=kb); return True
    return False
