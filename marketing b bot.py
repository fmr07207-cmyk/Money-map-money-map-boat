import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# এখানে তোমার টোকেন বসাও
BOT_TOKEN = "YOUR_BOT_TOKEN"
ADMIN_ID = 123456789  # এখানে তোমার এডমিন আইডি বসাও

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

# প্রতিদিনের লিংক স্টোর করার জন্য
daily_links = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 স্বাগতম! এখানে প্রতিদিন নতুন লিংক পাবেন।")

async def get_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    day = update.message.text.split(" ")[-1]  # যেমন: /link Monday
    link = daily_links.get(day, "❌ আজকের লিংক এখনো সেট করা হয়নি।")
    await update.message.reply_text(f"{day} এর লিংক: {link}")

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ আপনার এডমিন অনুমতি নেই।")
        return

    keyboard = [
        [InlineKeyboardButton("লিংক আপডেট", callback_data="update_link")],
        [InlineKeyboardButton("সব লিংক দেখাও", callback_data="show_links")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("⚙️ এডমিন প্যানেল:", reply_markup=reply_markup)

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "update_link":
        await query.edit_message_text("📝 নতুন লিংক সেট করতে `/setlink Day Link` ব্যবহার করুন।")
    elif query.data == "show_links":
        links_text = "\n".join([f"{day}: {link}" for day, link in daily_links.items()])
        await query.edit_message_text(f"📌 সব লিংক:\n{links_text if links_text else 'কোনো লিংক নেই'}")

async def set_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ আপনার এডমিন অনুমতি নেই।")
        return

    try:
        day, link = context.args[0], context.args[1]
        daily_links[day] = link
        await update.message.reply_text(f"✅ {day} এর লিংক আপডেট হয়েছে: {link}")
    except IndexError:
        await update.message.reply_text("⚠️ ব্যবহার করুন: `/setlink Day Link`")

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("link", get_link))
    app.add_handler(CommandHandler("admin", admin_panel))
    app.add_handler(CommandHandler("setlink", set_link))
    app.add_handler(CallbackQueryHandler(button))

    app.run_polling()

if __name__ == "__main__":
    main()