from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from telegram import Update
from telegram.ext import ContextTypes
import httpx
import json
from typing import List

# Configuration
BOT_TOKEN = "8542015867:AAE0q5B8Y__3BKp4K7DE5M-H-7RG8AFmLII"
ADMIN_IDS: List[int] = [123456789]  # Replace with actual admin user IDs
CHANNEL_ID = "@your_channel"  # Replace with your channel ID or @username
API_URL = "https://api.example.com/data"  # Replace with your API endpoint

# Helper function to check if user is admin
def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hello! Your bot is now running on PTB v20+ 🎉")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """Available commands:
/start - Start the bot
/help - Help menu
/post - (Admin only) Fetch data from API and post to channel
/setapi <url> - (Admin only) Set custom API URL
/setchannel <id> - (Admin only) Set channel ID"""
    await update.message.reply_text(help_text)

async def post_to_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Fetch data from API and post to channel (Admin only)"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ You don't have permission to use this command.")
        return
    
    await update.message.reply_text("🔄 Fetching data from API...")
    
    try:
        # Fetch data from API
        async with httpx.AsyncClient() as client:
            response = await client.get(API_URL, timeout=10.0)
            response.raise_for_status()
            data = response.json()
        
        # Format the message from JSON data
        message = format_message(data)
        
        # Post to channel
        await context.bot.send_message(
            chat_id=CHANNEL_ID,
            text=message,
            parse_mode='HTML'
        )
        
        await update.message.reply_text("✅ Successfully posted to channel!")
        
    except httpx.HTTPError as e:
        await update.message.reply_text(f"❌ Error fetching data: {str(e)}")
    except Exception as e:
        await update.message.reply_text(f"❌ Error posting to channel: {str(e)}")

def format_message(data: dict) -> str:
    """Format JSON data into a readable message"""
    # Customize this based on your API response structure
    # Example format:
    try:
        if isinstance(data, list):
            # If API returns a list
            message = "<b>📊 Latest Updates</b>\n\n"
            for item in data[:5]:  # Limit to 5 items
                title = item.get('title', 'No title')
                description = item.get('description', 'No description')
                message += f"• <b>{title}</b>\n{description}\n\n"
        else:
            # If API returns a single object
            message = "<b>📊 Update</b>\n\n"
            for key, value in data.items():
                message += f"<b>{key.capitalize()}:</b> {value}\n"
        
        return message
    except Exception as e:
        return f"<b>Raw Data:</b>\n<pre>{json.dumps(data, indent=2)}</pre>"

async def set_api_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set custom API URL (Admin only)"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ You don't have permission to use this command.")
        return
    
    if not context.args:
        await update.message.reply_text("Usage: /setapi <url>")
        return
    
    global API_URL
    API_URL = context.args[0]
    await update.message.reply_text(f"✅ API URL updated to: {API_URL}")

async def set_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set channel ID (Admin only)"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ You don't have permission to use this command.")
        return
    
    if not context.args:
        await update.message.reply_text("Usage: /setchannel <@channel or -100xxxxx>")
        return
    
    global CHANNEL_ID
    CHANNEL_ID = context.args[0]
    await update.message.reply_text(f"✅ Channel ID updated to: {CHANNEL_ID}")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("post", post_to_channel))
    app.add_handler(CommandHandler("setapi", set_api_url))
    app.add_handler(CommandHandler("setchannel", set_channel))

    print("🤖 Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()