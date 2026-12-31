import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Render থেকে আমরা নিরাপদে টোকেনটি নেব
TOKEN = os.environ.get("BOT_TOKEN")

# কেউ /start কমান্ড দিলে কী বলবে
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("হ্যালো! আমি ২৪ ঘণ্টা চালু থাকা একটি বট। আমাকে কিছু লিখুন!")

# কেউ /help কমান্ড দিলে কী বলবে
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("আপনি আমাকে 'হ্যালো', 'কেমন আছো' বা যেকোনো কিছু লিখে মেসেজ দিতে পারেন।")

# সাধারণ মেসেজের উত্তর
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()
    if "হ্যালো" in text or "hi" in text or "hello" in text:
        await update.message.reply_text("হ্যালো! কেমন আছেন?")
    elif "কেমন আছো" in text:
        await update.message.reply_text("আমি ভালো আছি! আপনি কেমন আছেন?")
    else:
        await update.message.reply_text(f"আপনি লিখেছেন: {update.message.text}")

# বটটিকে ২৪ ঘণ্টা জাগিয়ে রাখার জন্য একটি সাধারণ ওয়েব সার্ভার
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def run_web_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    server.serve_forever()

if __name__ == '__main__':
    # ব্যাকগ্রাউন্ডে ওয়েব সার্ভার চালু করা
    threading.Thread(target=run_web_server, daemon=True).start()
    
    # টেলিগ্রাম বট চালু করা
    print("বট চালু হচ্ছে...")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    app.run_polling(poll_interval=3)
    
