import os
import shutil
from os import execl
from time import sleep
from sys import executable
from pyrogram import Client, filters
from pyrogram.errors import FloodWait, RPCError
from bot import SUDO_USERS, DOWNLOAD_DIRECTORY, LOGGER


@Client.on_message(filters.private & filters.incoming & filters.command(['log']) & filters.user(SUDO_USERS), group=2)
def _send_log(client, message):
  with open('log.txt', 'rb') as f:
    try:
      client.send_document(
        message.chat.id,
        document=f,
        file_name=f.name,
        reply_to_message_id=message.id
        )
      LOGGER.info(f'Log file sent to {message.from_user.id}')
    except FloodWait as e:
      sleep(e.value)
    except RPCError as e:
      message.reply_text(e, quote=True)

@Client.on_message(filters.private & filters.incoming & filters.command(['restart']) & filters.user(SUDO_USERS), group=2)
def _restart(client, message):
  if os.path.isdir(DOWNLOAD_DIRECTORY):
    for entry in os.listdir(DOWNLOAD_DIRECTORY):
      if entry.endswith(('.session', '.session-journal')):
        continue
      entry_path = os.path.join(DOWNLOAD_DIRECTORY, entry)
      if os.path.isdir(entry_path):
        shutil.rmtree(entry_path)
      else:
        os.remove(entry_path)
  LOGGER.info('Cleaned DOWNLOAD_DIRECTORY successfully (preserved session files).')
  message.reply_text('**♻️Restarted Successfully !**', quote=True)
  LOGGER.info(f'{message.from_user.id}: Restarting...')
  execl(executable, executable, "-m", "bot")