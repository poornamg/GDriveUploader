from pyrogram import Client, filters
from bot.config import BotCommands, Messages
from bot.helpers.utils import CustomFilters
from bot.helpers.gdrive_utils import GoogleDrive
from bot.helpers.sql_helper import idsDB
from bot import LOGGER

@Client.on_message(filters.private & filters.incoming & filters.command(BotCommands.SetFolder) & CustomFilters.auth_users)
def _set_parent(client, message):
  user_id = message.from_user.id
  GoogleDrive(user_id)
  folder_id = idsDB.search_parent(user_id)
  folder_url = f"https://drive.google.com/drive/folders/{folder_id}"
  message.reply_text(
    f"🔒 **Upload Folder Locked**\n__This bot is restricted to your dedicated folder only:__\n[Telegram Uploads]({folder_url}) (`{folder_id}`)",
    quote=True,
    disable_web_page_preview=True
  )