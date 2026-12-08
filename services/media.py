from telegram.constants import ParseMode

def extract_payload(message):
    if message.text: return {"type":"text", "text":message.text, "parse_mode":"HTML"}
    caption=message.caption or ""
    for attr, kind in (("photo","photo"),("video","video"),("animation","animation"),("document","document"),("audio","audio"),("voice","voice"),("sticker","sticker"),("video_note","video_note"),("video","video")):
        value=getattr(message,attr,None)
        if value:
            if kind=="photo": value=value[-1]
            return {"type":kind,"file_id":value.file_id,"caption":caption,"parse_mode":"HTML"}
    if message.contact: return {"type":"contact","phone_number":message.contact.phone_number,"first_name":message.contact.first_name}
    if message.location: return {"type":"location","latitude":message.location.latitude,"longitude":message.location.longitude}
    return None

async def send_payload(bot, chat_id, payload, text_override=None):
    kind=payload.get("type"); cap=payload.get("caption","")
    if kind=="text": return await bot.send_message(chat_id, text_override if text_override is not None else payload.get("text",""), parse_mode=payload.get("parse_mode"))
    fid=payload.get("file_id")
    if kind=="photo": return await bot.send_photo(chat_id,fid,caption=cap,parse_mode=payload.get("parse_mode"))
    if kind=="video": return await bot.send_video(chat_id,fid,caption=cap,parse_mode=payload.get("parse_mode"))
    if kind=="animation": return await bot.send_animation(chat_id,fid,caption=cap,parse_mode=payload.get("parse_mode"))
    if kind=="document": return await bot.send_document(chat_id,fid,caption=cap,parse_mode=payload.get("parse_mode"))
    if kind=="audio": return await bot.send_audio(chat_id,fid,caption=cap,parse_mode=payload.get("parse_mode"))
    if kind=="voice": return await bot.send_voice(chat_id,fid)
    if kind=="sticker": return await bot.send_sticker(chat_id,fid)
    if kind=="video_note": return await bot.send_video_note(chat_id,fid)
    if kind=="contact": return await bot.send_contact(chat_id,payload['phone_number'],payload['first_name'])
    if kind=="location": return await bot.send_location(chat_id,payload['latitude'],payload['longitude'])
    raise ValueError(f"Unsupported payload type: {kind}")
