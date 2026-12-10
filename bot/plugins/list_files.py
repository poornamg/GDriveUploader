import math
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import MessageNotModified
from bot import LOGGER
from bot.config import BotCommands
from bot.helpers.utils import CustomFilters, humanbytes
from bot.helpers.gdrive_utils import GoogleDrive

ITEMS_PER_PAGE = 8


def _render_page(files, page: int):
    total = len(files)
    if total == 0:
        return "📂 **Your upload folder is empty.**", None

    total_pages = max(1, math.ceil(total / ITEMS_PER_PAGE))
    page = max(0, min(page, total_pages - 1))
    start = page * ITEMS_PER_PAGE
    page_files = files[start:start + ITEMS_PER_PAGE]

    lines = [f"📂 **Files in Upload Folder** (Page {page + 1}/{total_pages} — {total} total)\n"]
    toggle_buttons = []

    for idx, f in enumerate(page_files, start=start + 1):
        icon = "📁" if f['is_folder'] else "📄"
        safe_name = f['name'].replace('`', "'").replace('\n', ' ')
        size_str = f" ({humanbytes(f['size'])})" if f['size'] else ""
        status = "🌐 Public" if f['is_public'] else "🔒 Private"
        link_label = "Open Folder" if f['is_folder'] else "Direct Download"

        lines.append(f"{idx}. {icon} `{safe_name}`{size_str} — {status}")
        lines.append(f"   └ [{link_label}]({f['url']})")

        if f['is_public']:
            btn = InlineKeyboardButton(f"🔒 Make #{idx} Private", callback_data=f"prv+{f['id']}+{page}")
        else:
            btn = InlineKeyboardButton(f"🌐 Make #{idx} Public", callback_data=f"pub+{f['id']}+{page}")
        toggle_buttons.append(btn)

    # Arrange toggle buttons 2 per row
    keyboard = [toggle_buttons[i:i + 2] for i in range(0, len(toggle_buttons), 2)]

    # Pagination row
    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton("⬅️ Prev", callback_data=f"ls+{page - 1}"))
    nav_row.append(InlineKeyboardButton("🔄 Refresh", callback_data=f"ls+{page}"))
    if page < total_pages - 1:
        nav_row.append(InlineKeyboardButton("Next ➡️", callback_data=f"ls+{page + 1}"))
    keyboard.append(nav_row)

    return "\n".join(lines), InlineKeyboardMarkup(keyboard)


@Client.on_message(filters.private & filters.incoming & filters.command(BotCommands.List) & CustomFilters.auth_users)
def _list_files(client, message):
    user_id = message.from_user.id
    sent_message = message.reply_text("📂 **Fetching files...**", quote=True)
    try:
        files = GoogleDrive(user_id).list_parent_files()
        text, markup = _render_page(files, 0)
        sent_message.edit(text, reply_markup=markup, disable_web_page_preview=True)
    except Exception as e:
        LOGGER.error(f"ListFiles error for {user_id}: {e}")
        sent_message.edit(f"**ERROR:** ```{e}```")


list_callback_filter = filters.create(
    lambda _, __, query: query.data and query.data.startswith(("ls+", "pub+", "prv+"))
)


@Client.on_callback_query(list_callback_filter & CustomFilters.sudo_users)
def _list_callback(client, callback_query):
    user_id = callback_query.from_user.id
    parts = callback_query.data.split("+")
    action = parts[0]

    try:
        gdrive = GoogleDrive(user_id)
        if action == "ls":
            page = int(parts[1])
            callback_query.answer()
        elif action == "pub":
            file_id, page = parts[1], int(parts[2])
            gdrive.make_public(file_id)
            LOGGER.info(f"MakePublic:{user_id}:{file_id}")
            callback_query.answer("🌐 Link is now Public!", show_alert=False)
        elif action == "prv":
            file_id, page = parts[1], int(parts[2])
            gdrive.make_private(file_id)
            LOGGER.info(f"MakePrivate:{user_id}:{file_id}")
            callback_query.answer("🔒 Link is now Private!", show_alert=False)
        else:
            callback_query.answer()
            return

        files = gdrive.list_parent_files()
        text, markup = _render_page(files, page)
        try:
            callback_query.message.edit(text, reply_markup=markup, disable_web_page_preview=True)
        except MessageNotModified:
            pass
    except Exception as e:
        LOGGER.error(f"ListCallback error for {user_id}: {e}")
        callback_query.answer(f"Error: {str(e)[:180]}", show_alert=True)
