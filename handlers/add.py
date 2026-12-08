import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.filters import save_filter
from database.groups import list_connections
from services.media import extract_payload
from config import OWNER_ID


def parse_add_text(raw_text, replied=False):
    """Parse /add with quoted multi-word keywords."""
    if not raw_text:
        return None, None
    match = re.match(r"^\s*/(?:add|filter)(?:@\w+)?\s+(.+?)\s*$", raw_text, re.S | re.I)
    if not match:
        return None, None
    rest = match.group(1)
    quoted = re.match(r"^(?:\"([^\"]+)\"|'([^']+)')(?:\s+(.*))?$", rest, re.S)
    if quoted:
        keyword = (quoted.group(1) or quoted.group(2)).strip()
        return keyword, quoted.group(3)
    if replied:
        return rest.strip(), None
    parts = rest.split(None, 1)
    if len(parts) == 2:
        return parts[0].strip(), parts[1]
    return parts[0].strip(), None


async def add_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    user = update.effective_user
    chat = update.effective_chat
    if not msg or not user:
        return
    if chat.type == 'private' and user.id != OWNER_ID:
        await msg.reply_text('Private filter management is owner-only.')
        return

    keyword, response = parse_add_text(msg.text or msg.caption or '', replied=bool(msg.reply_to_message))
    if msg.reply_to_message:
        if not keyword:
            await msg.reply_text('Reply to a response with /add <keyword>. For multi-word keywords, use quotes: /add "Ruth & Boaz".')
            return
        payload = extract_payload(msg.reply_to_message)
        if not payload:
            await msg.reply_text('Unsupported replied message type.')
            return
    elif keyword and response:
        payload = {'type': 'text', 'text': response, 'parse_mode': 'HTML'}
    elif chat.type == 'private' and keyword and not response:
        context.user_data['pending_keyword'] = keyword
        context.user_data['wizard'] = {'step': 'payload', 'keyword': keyword}
        await msg.reply_text('Send the response message now (text or supported media).')
        return
    else:
        await msg.reply_text(
            'Usage: /add <keyword> <response> or reply to a message with /add <keyword>. '
            'For multi-word keywords, put the keyword in quotes, e.g. /add "Ruth & Boaz" <response>. '
            'In private chat use /builder for guided setup.'
        )
        return

    if chat.type == 'private':
        context.user_data['pending_keyword'] = keyword
        context.user_data['pending_payload'] = payload
        groups = list_connections(OWNER_ID)
        if not groups:
            await msg.reply_text('No groups connected. Add bot as admin, then run /connect in each group.')
            return
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton('🌐 All connected groups', callback_data='target:all')],
            [InlineKeyboardButton('🎯 Select groups', callback_data='target:select')]
        ])
        await msg.reply_text(f"Filter '{keyword}' ready. Choose target groups:", reply_markup=kb)
        return

    member = await context.bot.get_chat_member(chat.id, user.id)
    if member.status not in ('administrator', 'creator'):
        await msg.reply_text('Only group administrators can add filters.')
        return
    save_filter(chat.id, keyword, payload, user.id)
    await msg.reply_text(f"✅ Filter '{keyword}' saved.")
