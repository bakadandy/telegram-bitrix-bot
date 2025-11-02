import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(dotenv_path=Path(__file__).parent / '.env')

TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
MANAGER_CHAT_ID = int(os.getenv('MANAGER_CHAT_ID'))
BITRIX_WEBHOOK_URL = os.getenv('BITRIX_WEBHOOK_URL').rstrip('/')
BITRIX_STATUS_NEW = os.getenv('BITRIX_STATUS_NEW', 'NEW')
BITRIX_RESPONSIBLE_ID = int(os.getenv('BITRIX_RESPONSIBLE_ID'))
EXPIRED_HOURS = 2
EXPIRED_SECONDS = 10
