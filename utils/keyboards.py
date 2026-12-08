from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def home_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("➕ Add filter", callback_data="home:add"),
         InlineKeyboardButton("📋 View filters", callback_data="home:view")],
        [InlineKeyboardButton("📊 Statistics", callback_data="home:stats"),
         InlineKeyboardButton("🔗 Connections", callback_data="home:connections")],
        [InlineKeyboardButton("🧰 Builder", callback_data="home:builder"),
         InlineKeyboardButton("❓ Help", callback_data="home:help")]
    ])
