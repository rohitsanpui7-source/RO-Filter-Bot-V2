from telegram import Update,InlineKeyboardMarkup,InlineKeyboardButton
from telegram.ext import ContextTypes
from database.permissions import get_permissions,set_permission
from database.mongodb import db
from config import OWNER_ID,DEFAULT_DELETE_SECONDS
async def permissions_command(update:Update,context:ContextTypes.DEFAULT_TYPE):
    chat=update.effective_chat; user=update.effective_user
    if chat.type=='private': await update.effective_message.reply_text('Run /permissions in a group.'); return
    member=await context.bot.get_chat_member(chat.id,user.id)
    if member.status not in ('administrator','creator') and user.id!=OWNER_ID: await update.effective_message.reply_text('Only administrators can manage permissions.'); return
    rules=get_permissions(chat.id)
    kb=InlineKeyboardMarkup([[InlineKeyboardButton(f"{'✅' if v else '❌'} {k}",callback_data=f'perm:{k}:{0 if v else 1}') ] for k,v in rules.items()])
    await update.effective_message.reply_text('Tap a rule to toggle it:',reply_markup=kb)
async def permission_callback(update,context):
    q=update.callback_query; await q.answer(); parts=q.data.split(':')
    if len(parts)!=3:return
    key=parts[1]; value=parts[2]=='1'; set_permission(q.message.chat_id,key,value)
    rules=get_permissions(q.message.chat_id)
    kb=InlineKeyboardMarkup([[InlineKeyboardButton(f"{'✅' if v else '❌'} {k}",callback_data=f'perm:{k}:{0 if v else 1}') ] for k,v in rules.items()])
    await q.edit_message_reply_markup(reply_markup=kb)
async def autodelete_command(update:Update,context:ContextTypes.DEFAULT_TYPE):
    chat=update.effective_chat; msg=update.effective_message
    if chat.type=='private': await msg.reply_text('Run /autodelete in a group.'); return
    member=await context.bot.get_chat_member(chat.id,update.effective_user.id)
    if member.status not in ('administrator','creator'): await msg.reply_text('Only group admins can change this.'); return
    args=context.args; settings=db().groups.find_one({'chat_id':chat.id}) or {}
    if args and args[0].lower() in ('on','off'):
        enabled=args[0].lower()=='on'; seconds=int(args[1]) if len(args)>1 else DEFAULT_DELETE_SECONDS
        seconds=max(10,min(seconds,86400))
        db().groups.update_one({'chat_id':chat.id},{'$set':{'auto_delete_replies':enabled,'auto_delete_commands':enabled,'delete_seconds':seconds}},upsert=True)
        await msg.reply_text(f"Auto-delete {'enabled' if enabled else 'disabled'} for filter replies and bot commands. Delay: {seconds}s.")
    else:
        await msg.reply_text(f"Auto-delete is {'ON' if settings.get('auto_delete_replies',True) else 'OFF'}. Current delay: {settings.get('delete_seconds',DEFAULT_DELETE_SECONDS)} seconds. Use /autodelete on [seconds] or /autodelete off.")
