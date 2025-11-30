from telegram import Update
from telegram.ext import ContextTypes
import httpx
from utils import is_admin, fetch_api_data, format_message, validate_channel_id, validate_url
from config import get_channel_id, set_channel_id, get_api_url, set_api_url
from datetime import datetime
from typing import Any, Dict, List, Optional
import os

NOTICE_TIME_FORMAT = "%d-%m-%Y %H:%M"  # e.g. "12-10-2025 21:56"
LOCAL_PDF_PATH = r"C:/Users/thakr/OneDrive/Desktop/HimanshooResume.pdf"   # <-- change this
TARGET_CHAT_ID = get_channel_id()               # or numeric chat id / "@channelusername"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    await update.message.reply_text("Hello! Your bot is now running on PTB v20+ 🎉")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = """Available commands:
/start - Start the bot
/help - Help menu
/post - (Admin only) Fetch data from API and post to channel
/setapi <url> - (Admin only) Set custom API URL
/setchannel <id> - (Admin only) Set channel ID
/status - (Admin only) Show current configuration"""
    await update.message.reply_text(help_text)


def parse_notice_time(item: Dict[str, Any]) -> Optional[datetime]:
    """Parse notice_time from item or return None if unparsable."""
    val = item.get("notice_time")
    if not isinstance(val, str):
        return None
    try:
        # parse using provided format (assumes local/IST)
        return datetime.strptime(val, NOTICE_TIME_FORMAT)
    except Exception:
        return None

async def post_to_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Fetch only the latest 5 notices from the API response (explicitly uses 'notices')
    and post to the channel (Admin only).
    """
    user_id = update.effective_user.id

    if not is_admin(user_id):
        await update.message.reply_text("❌ You don't have permission to use this command.")
        return

    await update.message.reply_text("🔄 Fetching data from API...")

    try:
        # Fetch raw response (could be dict with 'notices')
        data = await fetch_api_data()

        # Expecting parent object with "notices" key per your sample
        if not isinstance(data, dict) or "notices" not in data or not isinstance(data["notices"], list):
            await update.message.reply_text("❌ API Error: expected a JSON object with a 'notices' list.")
            return

        items: List[Dict[str, Any]] = data["notices"]

        # Attach parsed datetimes (if possible) and sort by newest first
        parsed: List[tuple] = []
        for itm in items:
            dt = parse_notice_time(itm) if isinstance(itm, dict) else None
            parsed.append((dt, itm))

        # If any parsed datetimes exist, sort by them descending (newest first).
        if any(dt is not None for dt, _ in parsed):
            parsed.sort(key=lambda x: (x[0] is not None, x[0]), reverse=True)
            sorted_items = [itm for _, itm in parsed]
        else:
            # fallback: assume API already returned newest-first
            sorted_items = items

        # Take only the latest 5
        latest_items = sorted_items[:5]

        # Format and post
        message = format_message(latest_items)
        await context.bot.send_message(
            chat_id=get_channel_id(),
            text=message,
            parse_mode='HTML'
        )

        await update.message.reply_text("✅ Successfully posted latest 5 notices to channel!")

    except httpx.HTTPError as e:
        await update.message.reply_text(f"❌ Error fetching data: {str(e)}")
    except Exception as e:
        await update.message.reply_text(f"❌ Error posting to channel: {str(e)}")

async def set_api_url_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set custom API URL (Admin only)"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ You don't have permission to use this command.")
        return
    
    if not context.args:
        await update.message.reply_text(f"Usage: /setapi <url>\nCurrent API URL: {get_api_url()}")
        return
    
    new_url = context.args[0]
    
    if not validate_url(new_url):
        await update.message.reply_text("❌ Invalid URL format. URL must start with http:// or https://")
        return
    
    set_api_url(new_url)
    await update.message.reply_text(f"✅ API URL updated to: {new_url}")

async def set_channel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set channel ID (Admin only)"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ You don't have permission to use this command.")
        return
    
    if not context.args:
        await update.message.reply_text(f"Usage: /setchannel <@channel or -100xxxxx>\nCurrent channel: {get_channel_id()}")
        return
    
    new_channel = context.args[0]
    
    if not validate_channel_id(new_channel):
        await update.message.reply_text("❌ Invalid channel ID format. Use @channelname or -100xxxxxxxxx")
        return
    
    set_channel_id(new_channel)
    await update.message.reply_text(f"✅ Channel ID updated to: {new_channel}")

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show current bot configuration (Admin only)"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ You don't have permission to use this command.")
        return
    
    status_text = f"""<b>🤖 Bot Configuration Status</b>

<b>Channel ID:</b> <code>{get_channel_id()}</code>
<b>API URL:</b> <code>{get_api_url()}</code>
<b>Your User ID:</b> <code>{user_id}</code>
<b>Admin Status:</b> ✅ Verified"""
    
    await update.message.reply_text(status_text, parse_mode='HTML')



async def send_pdf_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You don't have permission to use this command.")
        return

    if not os.path.isfile(LOCAL_PDF_PATH):
        await update.message.reply_text(f"❌ PDF not found at: {LOCAL_PDF_PATH}")
        return

    await update.message.reply_text("📎 Sending PDF...")

    try:
        # open as binary and send
        with open(LOCAL_PDF_PATH, "rb") as f:
            await context.bot.send_document(
                chat_id=TARGET_CHAT_ID,
                document=f,
                filename=os.path.basename(LOCAL_PDF_PATH),
                caption="Here is the PDF"
            )
        await update.message.reply_text("✅ PDF sent.")
    except Exception as e:
        await update.message.reply_text(f"❌ Error sending PDF: {e}")