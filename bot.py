import gspread
from google.oauth2.service_account import Credentials
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from datetime import datetime

# CONFIGURE THESE:
TELEGRAM_BOT_TOKEN = 'PASTE_TELEGRAM_TOKEN_HERE'
SPREADSHEET_NAME = 'Tasks'

# Google Sheets setup
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]

creds = Credentials.from_service_account_file(
    r'C:\Users\Neo Malesa UPNG\Documents\Projects\neo-tasks-telegram-bot\credentials.json',
    scopes=SCOPES
)

client = gspread.authorize(creds)
sheet = client.open(SPREADSHEET_NAME).sheet1

# Get today's tasks
def get_today_tasks():
    today = datetime.today().strftime('%Y-%m-%d')
    rows = sheet.get_all_records()
    result = []
    for row in rows:
        if row['Due Date'] == today and row['Status'].lower() != 'done':
            result.append(f"{row['ID']}. {row['Task']}")
    return "\n".join(result) if result else "No tasks for today."

# Mark task as done
def mark_done(task_id):
    cell = sheet.find(str(task_id))
    if cell and cell.col == 1:
        sheet.update_cell(cell.row, 4, 'Done')
        return True
    return False

# /todo command
async def todo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tasks = get_today_tasks()
    await update.message.reply_text(f"Today's To-Do List:\n{tasks}")

# /done command
async def done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /done <task_id>")
        return
    if mark_done(context.args[0]):
        await update.message.reply_text("Task marked as done.")
    else:
        await update.message.reply_text("Task not found.")

# Run bot
app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
app.add_handler(CommandHandler("todo", todo))
app.add_handler(CommandHandler("done", done))

print("Bot is running...")
app.run_polling()
