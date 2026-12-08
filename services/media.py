import re
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


_BUTTON_RE = re.compile(r"\[([^\]]+)\]\(buttonurl:(https?://[^)\s]+)\)", re.I)


def extract_buttons(text):
    """Convert [label](buttonurl:https://...) tokens into Telegram inline buttons."""
    if not text:
        return text, None
    matches = list(_BUTTON_RE.finditer(text))
    if not matches:
        return text, None
    rows = [[InlineKeyboardButton(m.group(1).strip(), url=m.group(2).strip())] for m in matches]
    cleaned = _BUTTON_RE.sub('', text)
    cleaned = re.sub(r"[ \t]+\n", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return cleaned, InlineKeyboardMarkup(rows)


def extract_payload(message):
    if message.text:
        return {"type": "text", "text": message.text, "parse_mode": "HTML"}
    caption = message.caption or ""
    for attr, kind in (("photo", "photo"), ("video", "video"), ("animation", "animation"), ("document", "document"), ("audio", "audio"), ("voice", "voice"), ("sticker", "sticker"), ("video_note", "video_note")):
        value = getattr(message, attr, None)
        if value:
            if kind == "photo":
                value = value[-1]
            return {"type": kind, "file_id": value.file_id, "caption": caption, "parse_mode": "HTML"}
    if message.contact:
        return {"type": "contact", "phone_number": message.contact.phone_number, "first_name": message.contact.first_name}
    if message.location:
        return {"type": "location", "latitude": message.location.latitude, "longitude": message.location.longitude}
    return None


async def send_payload(bot, chat_id, payload, text_override=None):
    kind = payload.get("type")
    cap = payload.get("caption", "")
    if kind == "text":
        text = text_override if text_override is not None else payload.get("text", "")
        text, markup = extract_buttons(text)
        return await bot.send_message(chat_id, text, parse_mode=payload.get("parse_mode"), reply_markup=markup)
    if kind in ("photo", "video", "animation", "document", "audio"):
        cap, markup = extract_buttons(cap)
        method = {
            "photo": bot.send_photo, "video": bot.send_video, "animation": bot.send_animation,
            "document": bot.send_document, "audio": bot.send_audio
        }[kind]
        return await method(chat_id, payload.get("file_id"), caption=cap, parse_mode=payload.get("parse_mode"), reply_markup=markup)
    fid = payload.get("file_id")
    if kind == "voice":
        return await bot.send_voice(chat_id, fid)
    if kind == "sticker":
        return await bot.send_sticker(chat_id, fid)
    if kind == "video_note":
        return await bot.send_video_note(chat_id, fid)
    if kind == "contact":
        return await bot.send_contact(chat_id, payload['phone_number'], payload['first_name'])
    if kind == "location":
        return await bot.send_location(chat_id, payload['latitude'], payload['longitude'])
    raise ValueError(f"Unsupported payload type: {kind}")
