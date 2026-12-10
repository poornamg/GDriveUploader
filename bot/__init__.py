import os
import logging

logging.basicConfig(
    level=logging.INFO,
    handlers=[logging.FileHandler('log.txt'), logging.StreamHandler()],
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
LOGGER = logging.getLogger(__name__)
logging.getLogger("pyrogram").setLevel(logging.WARNING)


ENV = bool(os.environ.get('ENV', False))
try:
  if ENV:
    BOT_TOKEN = os.environ['BOT_TOKEN']
    APP_ID = os.environ['APP_ID']
    API_HASH = os.environ['API_HASH']
    DATABASE_URL = os.environ['DATABASE_URL']
    SUDO_USERS = os.environ.get('SUDO_USERS', '')
    SUPPORT_CHAT_LINK = os.environ.get('SUPPORT_CHAT_LINK', '')
    DOWNLOAD_DIRECTORY = os.environ.get("DOWNLOAD_DIRECTORY", "./downloads/")
    G_DRIVE_CLIENT_ID = os.environ['G_DRIVE_CLIENT_ID']
    G_DRIVE_CLIENT_SECRET = os.environ['G_DRIVE_CLIENT_SECRET']
  else:
    from bot.config import config
    BOT_TOKEN = config.BOT_TOKEN
    APP_ID = config.APP_ID
    API_HASH = config.API_HASH
    DATABASE_URL = config.DATABASE_URL
    SUDO_USERS = config.SUDO_USERS
    SUPPORT_CHAT_LINK = config.SUPPORT_CHAT_LINK
    DOWNLOAD_DIRECTORY = config.DOWNLOAD_DIRECTORY
    G_DRIVE_CLIENT_ID = config.G_DRIVE_CLIENT_ID
    G_DRIVE_CLIENT_SECRET = config.G_DRIVE_CLIENT_SECRET
  SUDO_USERS = list(set(int(x) for x in (SUDO_USERS or '').split()))
except KeyError as e:
  LOGGER.error(f'Missing required configuration value: {e}. Exiting now.')
  exit(1)