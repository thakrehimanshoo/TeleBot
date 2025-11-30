from telegram.ext import ApplicationBuilder, CommandHandler
from config import BOT_TOKEN
from handlers import (
    start,
    help_command,
    post_to_channel,
    set_api_url_command,
    set_channel_command,
    status_command,
    send_pdf_handler
)

def main():
    """Main function to run the bot"""
    # Build application
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Register command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("post", post_to_channel))
    app.add_handler(CommandHandler("setapi", set_api_url_command))
    app.add_handler(CommandHandler("setchannel", set_channel_command))
    app.add_handler(CommandHandler("status", status_command))
    app.add_handler(CommandHandler("sendpdf", send_pdf_handler))

    # Start the bot
    print("🤖 Bot is running...")
    print("Press Ctrl+C to stop")
    app.run_polling()

if __name__ == "__main__":
    main()