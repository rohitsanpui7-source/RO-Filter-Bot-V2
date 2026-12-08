from datetime import datetime, timezone, timedelta
from telegram.error import TelegramError, BadRequest
from database.mongodb import db

def schedule_delete(chat_id,message_id,seconds):
    db().delete_jobs.insert_one({'chat_id':int(chat_id),'message_id':int(message_id),'run_at':datetime.now(timezone.utc)+timedelta(seconds=max(1,int(seconds))),'attempts':0})

async def process_due_jobs(context):
    now=datetime.now(timezone.utc)
    for job in list(db().delete_jobs.find({'run_at':{'$lte':now}}).limit(100)):
        try: await context.bot.delete_message(job['chat_id'],job['message_id'])
        except (TelegramError, BadRequest): pass
        finally: db().delete_jobs.delete_one({'_id':job['_id']})
