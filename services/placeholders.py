def render(text, user, chat):
    first = (user.first_name or "there")
    mention = f'<a href="tg://user?id={user.id}">{first}</a>'
    chat_name = getattr(chat, "title", None) or getattr(chat, "first_name", None) or "this chat"
    return (text.replace("{first}", first)
                .replace("{mention}", mention)
                .replace("{chat}", chat_name))
