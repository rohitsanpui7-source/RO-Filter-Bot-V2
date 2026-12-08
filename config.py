import os
from dotenv import load_dotenv
load_dotenv()
BOT_TOKEN=os.getenv('BOT_TOKEN','').strip()
OWNER_ID=int(os.getenv('OWNER_ID','0'))
MONGODB_URI=os.getenv('MONGODB_URI','').strip()
DATABASE_NAME=os.getenv('DATABASE_NAME','ro_filter_bot')
DEFAULT_DELETE_SECONDS=int(os.getenv('DEFAULT_DELETE_SECONDS','300'))
TIMEZONE=os.getenv('TIMEZONE','Asia/Kolkata')
def validate_config():
    missing=[]
    if not BOT_TOKEN: missing.append('BOT_TOKEN')
    if not MONGODB_URI: missing.append('MONGODB_URI')
    if OWNER_ID<=0: missing.append('OWNER_ID')
    if missing: raise RuntimeError('Missing/invalid environment settings: '+', '.join(missing))
