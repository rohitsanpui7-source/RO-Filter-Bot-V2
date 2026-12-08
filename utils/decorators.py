from functools import wraps
from config import OWNER_ID

def owner_only(func):
    @wraps(func)
    async def wrapper(update, context, *args, **kwargs):
        user = update.effective_user
        if not user or user.id != OWNER_ID:
            if update.effective_message:
                await update.effective_message.reply_text("⛔ This command is restricted to the bot owner.")
            return
        return await func(update, context, *args, **kwargs)
    return wrapper
