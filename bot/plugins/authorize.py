import re
import json
from httplib2 import Http
from bot import LOGGER, G_DRIVE_CLIENT_ID, G_DRIVE_CLIENT_SECRET
from bot.config import Messages
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from oauth2client.client import OAuth2WebServerFlow, FlowExchangeError
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from urllib.parse import urlparse, parse_qs
from bot.helpers.sql_helper import gDriveDB, idsDB
from bot.helpers.gdrive_utils import GoogleDrive
from bot.config import BotCommands
from bot.helpers.utils import CustomFilters


OAUTH_SCOPE = "https://www.googleapis.com/auth/drive.file"
REDIRECT_URI = "http://localhost"
DEFAULT_UPLOAD_FOLDER = "Telegram Uploads"

flows = {}

@Client.on_message(filters.private & filters.incoming & filters.command(BotCommands.Authorize) & CustomFilters.sudo_users)
async def _auth(client, message):
  user_id = message.from_user.id
  creds = gDriveDB.search(user_id)
  if creds is not None:
    creds.refresh(Http())
    gDriveDB._set(user_id, creds)
    await message.reply_text(Messages.ALREADY_AUTH, quote=True)
  else:
    try:
      flow = OAuth2WebServerFlow(
              G_DRIVE_CLIENT_ID,
              G_DRIVE_CLIENT_SECRET,
              OAUTH_SCOPE,
              redirect_uri=REDIRECT_URI
      )
      flows[user_id] = flow
      auth_url = flow.step1_get_authorize_url()
      LOGGER.info(f'AuthURL:{user_id}')
      await message.reply_text(
        text=Messages.AUTH_TEXT.format(auth_url),
        quote=True,
        reply_markup=InlineKeyboardMarkup(
                  [[InlineKeyboardButton("Authorization URL", url=auth_url)]]
              )
        )
    except Exception as e:
      await message.reply_text(f"**ERROR:** ```{e}```", quote=True)

@Client.on_message(filters.private & filters.incoming & filters.command(BotCommands.Revoke) & CustomFilters.auth_users)
def _revoke(client, message):
  user_id = message.from_user.id
  try:
    flows.pop(user_id, None)
    gDriveDB._clear(user_id)
    idsDB._clear(user_id)
    LOGGER.info(f'Revoked:{user_id}')
    message.reply_text(Messages.REVOKED, quote=True)
  except Exception as e:
    message.reply_text(f"**ERROR:** ```{e}```", quote=True)


@Client.on_message(filters.private & filters.incoming & filters.text & ~CustomFilters.auth_users & CustomFilters.sudo_users)
async def _token(client, message):
  text = message.text.strip()
  if text.startswith("http://localhost") and "code=" in text:
    token = parse_qs(urlparse(text).query).get("code", [""])[0]
  else:
    token = text.split()[-1]
  WORD = len(token)
  if WORD > 50 and token[1] == "/":
    user_id = message.from_user.id
    flow = flows.get(user_id)
    if flow:
      try:
        sent_message = await message.reply_text("🕵️**Checking received code...**", quote=True)
        creds = flow.step2_exchange(token)
        gDriveDB._set(user_id, creds)
        folder_id = GoogleDrive(user_id).create_or_get_default_folder(DEFAULT_UPLOAD_FOLDER)
        idsDB._set(user_id, folder_id)
        LOGGER.info(f'AuthSuccess: {user_id}, DefaultFolder: {folder_id}')
        folder_url = f"https://drive.google.com/drive/folders/{folder_id}"
        await sent_message.edit(
          f"{Messages.AUTH_SUCCESSFULLY}\n\n📁 **Default Upload Folder:** [{DEFAULT_UPLOAD_FOLDER}]({folder_url})"
        )
        flows.pop(user_id, None)
      except FlowExchangeError:
        await sent_message.edit(Messages.INVALID_AUTH_CODE)
      except Exception as e:
        await sent_message.edit(f"**ERROR:** ```{e}```")
    else:
        await message.reply_text(Messages.FLOW_IS_NONE, quote=True)
