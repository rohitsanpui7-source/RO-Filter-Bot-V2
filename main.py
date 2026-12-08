import logging
from telegram.ext import Application,CommandHandler,MessageHandler,CallbackQueryHandler,filters
from config import BOT_TOKEN,validate_config,OWNER_ID
from database.mongodb import connect
from utils.logger import setup_logging
from handlers.start import start
from handlers.help import help_command
from handlers.add import add_command
from handlers.view import view_command
from handlers.stats import stats_command
from handlers.builder import builder_command,wizard_message
from handlers.delete import delete_command
from handlers.connect import connect_command
from handlers.connections import connections_command,connection_callback
from handlers.permissions import permissions_command,permission_callback,autodelete_command
from handlers.migrate import migrate_command
from handlers.id import id_command
from handlers.callbacks import callback_router
from services.filter_engine import handle_group_message
from services.deletion import process_due_jobs
from database.groups import disconnect_group,set_active

async def post_init(app):
    connect(); logging.info('MongoDB connected. RO Filter Bot V2 ready.')
async def disconnect_command(update,context):
    if update.effective_chat.type=='private': await update.effective_message.reply_text('Run /disconnect in the group you want to disconnect.'); return
    if update.effective_user.id!=OWNER_ID:
        member=await context.bot.get_chat_member(update.effective_chat.id,update.effective_user.id)
        if member.status not in ('administrator','creator'): await update.effective_message.reply_text('Only admins can disconnect.'); return
    ok=disconnect_group(OWNER_ID,update.effective_chat.id)
    await update.effective_message.reply_text('Group disconnected.' if ok else 'This group was not connected.')
async def delall_command(update,context):
    from database.filters import delete_all
    chat=update.effective_chat; user=update.effective_user
    if chat.type not in ('group','supergroup'):
        await update.effective_message.reply_text('Run /delall inside the target group.'); return
    member=await context.bot.get_chat_member(chat.id,user.id)
    if member.status not in ('administrator','creator') and user.id!=OWNER_ID:
        await update.effective_message.reply_text('Only group administrators can delete all filters.'); return
    count=delete_all(chat.id)
    await update.effective_message.reply_text(f'🗑 Deleted {count} filters.')
async def cancel_command(update,context):
    context.user_data.pop('wizard',None); context.user_data.pop('pending_keyword',None); context.user_data.pop('pending_payload',None)
    await update.effective_message.reply_text('Cancelled.')
async def delete_command_message(update,context):
    msg=update.effective_message; chat=update.effective_chat
    if not msg or not chat or chat.type not in ('group','supergroup'): return
    if not msg.text or not msg.text.startswith('/'): return
    settings=__import__('database.mongodb',fromlist=['db']).db().groups.find_one({'chat_id':chat.id}) or {}
    if settings.get('auto_delete_commands',True):
        from services.deletion import schedule_delete
        schedule_delete(chat.id,msg.message_id,settings.get('delete_seconds',300))

def main():
    setup_logging(); validate_config(); app=Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    commands={'start':start,'help':help_command,'add':add_command,'filter':add_command,'view':view_command,'filters':view_command,'stats':stats_command,'builder':builder_command,'del':delete_command,'delall':delall_command,'connect':connect_command,'connections':connections_command,'disconnect':disconnect_command,'permissions':permissions_command,'autodelete':autodelete_command,'migrate':migrate_command,'id':id_command,'cancel':cancel_command}
    for name,fn in commands.items(): app.add_handler(CommandHandler(name,fn))
    async def switch_command(update,context):
        if update.effective_user.id!=OWNER_ID or not context.args:
            await update.effective_message.reply_text('Usage: /switch <connected_chat_id> (owner only).'); return
        try: cid=int(context.args[0])
        except ValueError:
            await update.effective_message.reply_text('Chat ID must be numeric.'); return
        ok=set_active(OWNER_ID,cid)
        await update.effective_message.reply_text('Active group switched.' if ok else 'That group is not connected.')
    app.add_handler(CommandHandler('switch',switch_command))
    app.add_handler(CallbackQueryHandler(connection_callback,pattern=r'^(switch|disconnect):-?\d+$'))
    app.add_handler(CallbackQueryHandler(permission_callback,pattern=r'^perm:'))
    app.add_handler(CallbackQueryHandler(callback_router))
    app.add_handler(MessageHandler(filters.ALL & filters.ChatType.PRIVATE & ~filters.COMMAND,wizard_message),group=0)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,handle_group_message),group=1)
    app.add_handler(MessageHandler(filters.CAPTION & filters.ChatType.GROUPS,handle_group_message),group=1)
    app.add_handler(MessageHandler(filters.COMMAND & filters.ChatType.GROUPS,delete_command_message),group=2)
    app.job_queue.run_repeating(process_due_jobs,interval=10,first=10,name='persistent_delete_jobs')
    logging.info('RO Filter Bot polling started.')
    app.run_polling(allowed_updates=['message','callback_query','my_chat_member','chat_member'])
if __name__=='__main__': main()
