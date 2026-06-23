import sqlite3

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = "8615953315:AAEpQiNXk7AUTi-_tsGvoAMNTmKbR81idN8"

ADMIN_ID = 8512218669

db = sqlite3.connect("database.db", check_same_thread=False)
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    name TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS register_stock (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    gmail TEXT,
    password TEXT
)
""")

db.commit()

db.commit()

def add_user(user_id, name):
    cursor.execute(
        "INSERT OR IGNORE INTO users VALUES (?, ?)",
        (user_id, name)
    )
    db.commit()

admin_action = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    add_user(
        user.id,
        user.first_name
    )

    keyboard = [
        ["📧 Register A New Gmail", "🛒 Buy Gmail Account"],
        ["💰 Sell A New Gmail", "👤 My Account"],
        ["💳 Balance", "🏧 Withdraw"],
        ["🆘 Help", "📊 Dashboard"]
    ]

    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )

    await update.message.reply_text(
        "👋 Welcome to Gmail Marketplace Bot",
        reply_markup=reply_markup
    )
    
async def get_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Your ID: {update.effective_user.id}"
    )

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Access Denied")
        return

    total_users = cursor.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    keyboard = [
        ["➕ Add Register Task", "➖ Remove Register Task"],
        ["📊 Statistics", "👥 Users"]
    ]

    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )

    await update.message.reply_text(
        f"👑 Admin Panel\n\n👥 Total Users: {total_users}",
        reply_markup=reply_markup
    )
   
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user_id = update.effective_user.id

    await update.message.reply_text(
        f"You clicked: {text}"
    )

    if user_id in admin_action:

        if admin_action[user_id] == "add_task":

            await update.message.reply_text(
                f"✅ Task Added:\n\n{text}"
            )

            del admin_action[user_id]
            return

        elif admin_action[user_id] == "add_stock":

            data = text.split("\n")
        
app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("id", get_id))
app.add_handler(CommandHandler("admin", admin))

app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, buttons))

print("Bot Started...")
app.run_polling()
