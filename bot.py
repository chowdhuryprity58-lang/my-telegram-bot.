import os
import json
import threading
import uuid
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
DATA_FILE = "bot_data.json"

DEFAULT_DATA = {
    "welcome_text": "হ্যালো! স্বাগতম আমাদের বটে। নিচের যেকোনো বাটনে ক্লিক করুন:",
    "buttons": [
        {
            "id": "b1",
            "name": "🛍️ আমাদের সার্ভিস",
            "type": "text",
            "value": "আমাদের সার্ভিসসমূহ:\n\n১. প্রিমিয়াম প্রোডাক্ট\n২. ২৪ ঘণ্টা সাপোর্ট\n৩. দ্রুত ডেলিভারি"
        },
        {
            "id": "b2",
            "name": "📞 যোগাযোগ",
            "type": "text",
            "value": "যোগাযোগ করতে মেসেজ দিন: @YourUsername"
        },
        {
            "id": "b3",
            "name": "🌐 আমাদের চ্যানেল",
            "type": "url",
            "value": "https://t.me/telegram"
        }
    ]
}

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return DEFAULT_DATA.copy()

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_main_keyboard(data):
    keyboard = []
    row = []
    for btn in data["buttons"]:
        if btn["type"] == "url":
            button = InlineKeyboardButton(btn["name"], url=btn["value"])
        else:
            button = InlineKeyboardButton(btn["name"], callback_data=f"btn_{btn['id']}")
        row.append(button)
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    return InlineKeyboardMarkup(keyboard)

def get_admin_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("➕ নতুন বাটন যোগ করুন", callback_data="adm_add")],
        [InlineKeyboardButton("🗑️ বাটন ডিলিট করুন", callback_data="adm_del_list")],
        [InlineKeyboardButton("✏️ স্বাগতম মেসেজ বদলান", callback_data="adm_welcome")],
        [InlineKeyboardButton("🔙 সাধারণ মেনু দেখুন", callback_data="main_menu")],
    ])

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    user = update.effective_user
    await update.message.reply_text(data["welcome_text"], reply_markup=get_main_keyboard(data))

    # নতুন কাস্টমার এলে অ্যাডমিনকে নোটিফিকেশন পাঠানো
    if ADMIN_ID and user.id != ADMIN_ID:
        username = f"@{user.username}" if user.username else "নেই"
        notify_text = (
            f"🔔 **নতুন কাস্টমার এসেছে!**\n\n"
            f"👤 নাম: {user.full_name}\n"
            f"🔗 ইউজারনেম: {username}\n"
            f"🆔 আইডি: `{user.id}`"
        )
        try:
            await context.bot.send_message(chat_id=ADMIN_ID, text=notify_text, parse_mode="Markdown")
        except Exception:
            pass

async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("দুঃখিত, এই কমান্ডটি শুধু অ্যাডমিনের জন্য।")
        return
    context.user_data.clear()
    await update.message.reply_text(
        "🔧 **অ্যাডমিন প্যানেল**\n\nএখান থেকে আপনি নিজের মতো নতুন বাটন যোগ বা ডিলিট করতে পারবেন:",
        reply_markup=get_admin_keyboard(),
        parse_mode="Markdown"
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = load_data()
    user_id = update.effective_user.id
    cb = query.data

    if cb == "adm_add" and user_id == ADMIN_ID:
        context.user_data["step"] = "add_name"
        await query.edit_message_text("✍️ **ধাপ ১:** নতুন বাটনের **নাম** লিখে পাঠান (যেমন: 🎁 আজকের অফার):\n\n(বাতিল করতে /admin লিখুন)")
        return

    if cb in ("type_text", "type_url") and user_id == ADMIN_ID:
        btn_type = "text" if cb == "type_text" else "url"
        context.user_data["new_btn_type"] = btn_type
        context.user_data["step"] = "add_value"
        if btn_type == "text":
            await query.edit_message_text("✍️ **ধাপ ৩:** এই বাটনে ক্লিক করলে **কী লেখা দেখাবে**, তা লিখে পাঠান:")
        else:
            await query.edit_message_text("🔗 **ধাপ ৩:** এই বাটনে ক্লিক করলে কোন **লিংকে** যাবে, তা পাঠান (অবশ্যই `https://` দিয়ে শুরু হতে হবে):")
        return

    if cb == "adm_del_list" and user_id == ADMIN_ID:
        if not data["buttons"]:
            await query.edit_message_text("ডিলিট করার মতো কোনো বাটন নেই।", reply_markup=get_admin_keyboard())
            return
        kb = [[InlineKeyboardButton(f"❌ {b['name']}", callback_data=f"del_{b['id']}")] for b in data["buttons"]]
        kb.append([InlineKeyboardButton("🔙 অ্যাডমিন প্যানেলে ফিরুন", callback_data="adm_back")])
        await query.edit_message_text("যে বাটনটি মুছে ফেলতে চান সেটিতে ক্লিক করুন:", reply_markup=InlineKeyboardMarkup(kb))
        return

    if cb.startswith("del_") and user_id == ADMIN_ID:
        btn_id = cb.replace("del_", "")
        data["buttons"] = [b for b in data["buttons"] if b["id"] != btn_id]
        save_data(data)
        await query.edit_message_text("✅ বাটনটি সফলভাবে ডিলিট করা হয়েছে!", reply_markup=get_admin_keyboard())
        return

    if cb == "adm_welcome" and user_id == ADMIN_ID:
        context.user_data["step"] = "edit_welcome"
        await query.edit_message_text("✍️ নতুন **স্বাগতম মেসেজটি** লিখে পাঠান:\n\n(বাতিল করতে /admin লিখুন)")
        return

    if cb == "adm_back" and user_id == ADMIN_ID:
        context.user_data.clear()
        await query.edit_message_text("🔧 **অ্যাডমিন প্যানেল**", reply_markup=get_admin_keyboard(), parse_mode="Markdown")
        return

    if cb.startswith("btn_"):
        btn_id = cb.replace("btn_", "")
        target = next((b for b in data["buttons"] if b["id"] == btn_id), None)
        if target:
            back_markup = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 মূল মেনুতে ফিরুন", callback_data="main_menu")]])
            await query.edit_message_text(target["value"], reply_markup=back_markup)
        return

    if cb == "main_menu":
        await query.edit_message_text(data["welcome_text"], reply_markup=get_main_keyboard(data))

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    step = context.user_data.get("step")

    # অ্যাডমিন এডিটিং মোড
    if user_id == ADMIN_ID and step:
        text = update.message.text.strip()
        data = load_data()

        if step == "edit_welcome":
            data["welcome_text"] = text
            save_data(data)
            context.user_data.clear()
            await update.message.reply_text("✅ স্বাগতম মেসেজ আপডেট হয়েছে!", reply_markup=get_admin_keyboard())
            return

        if step == "add_name":
            context.user_data["new_btn_name"] = text
            context.user_data["step"] = None
            kb = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("📝 লেখা (Text) দেখাবে", callback_data="type_text"),
                    InlineKeyboardButton("🔗 লিংক (URL) ওপেন করবে", callback_data="type_url")
                ]
            ])
            await update.message.reply_text("**ধাপ ২:** এই বাটনে ক্লিক করলে কী হবে? সিলেক্ট করুন:", reply_markup=kb, parse_mode="Markdown")
            return

        if step == "add_value":
            btn_type = context.user_data.get("new_btn_type")
            if btn_type == "url" and not text.startswith(("http://", "https://")):
                await update.message.reply_text("⚠️ লিংকটি অবশ্যই `https://` দিয়ে শুরু হতে হবে। আবার পাঠান:")
                return
            
            new_btn = {
                "id": uuid.uuid4().hex[:6],
                "name": context.user_data["new_btn_name"],
                "type": btn_type,
                "value": text
            }
            data["buttons"].append(new_btn)
            save_data(data)
            context.user_data.clear()
            await update.message.reply_text(
                f"✅ **'{new_btn['name']}'** বাটনটি সফলভাবে যোগ করা হয়েছে!",
                reply_markup=get_admin_keyboard(),
                parse_mode="Markdown"
            )
            return

    # কাস্টমার মেসেজ পাঠালে অ্যাডমিনকে জানানো
    if ADMIN_ID and user_id != ADMIN_ID:
        username = f"@{user.username}" if user.username else "নেই"
        forward_text = (
            f"💬 **কাস্টমারের নতুন মেসেজ!**\n\n"
            f"👤 নাম: {user.full_name} ({username})\n"
            f"🆔 আইডি: `{user.id}`\n\n"
            f"📩 মেসেজ:\n{update.message.text}"
        )
        try:
            await context.bot.send_message(chat_id=ADMIN_ID, text=forward_text, parse_mode="Markdown")
        except Exception:
            pass

    await update.message.reply_text("আপনার মেসেজটি অ্যাডমিনের কাছে পাঠানো হয়েছে। দয়া করে /start লিখে বাটনগুলো দেখুন।")

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def run_web_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()

if __name__ == "__main__":
    threading.Thread(target=run_web_server, daemon=True).start()
    print("নোটিফিকেশনসহ বট চালু হচ্ছে...")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("admin", admin_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling(poll_interval=3)
