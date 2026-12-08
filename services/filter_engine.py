import re, logging
from database.filters import list_filters, increment_use
from services.media import send_payload
from services.placeholders import render
from services.deletion import schedule_delete
from config import DEFAULT_DELETE_SECONDS
from database.mongodb import db

def matches(text, keyword):
    if not text or not keyword: return False
    return re.search(r"(?<!\w)"+re.escape(keyword)+r"(?!\w)", text, flags=re.IGNORECASE) is not None

async def handle_group_message(update, context):
    message=update.effective_message; chat=update.effective_chat
    if not message or not chat or chat.type not in ("group","supergroup") or message.from_user and message.from_user.is_bot: return
    body=message.text or message.caption or ""
    if not body or body.startswith("/"): return
    docs=list_filters(chat.id, limit=1000); found=[]
    for item in docs:
        words=[item.get('keyword','')]+item.get('aliases',[])
        if any(matches(body,w) for w in words): found.append(item)
    if not found: return
    item=max(found,key=lambda x:max([len(x.get('keyword',''))]+[len(a) for a in x.get('aliases',[])]))
    try:
        payload=item['payload']; override=None
        if payload.get('type')=='text': override=render(payload.get('text',''),message.from_user,chat)
        sent=await send_payload(context.bot,chat.id,payload,override)
        increment_use(chat.id,item['keyword'])
        settings=db().groups.find_one({'chat_id':chat.id}) or {}
        if settings.get('auto_delete_replies', True): schedule_delete(chat.id,sent.message_id,settings.get('delete_seconds',DEFAULT_DELETE_SECONDS))
    except Exception: logging.exception('Filter response failed in %s',chat.id)
