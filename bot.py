import os
import re
import logging
import asyncio
import json
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import gspread
from google.oauth2.service_account import Credentials

TOKEN = "9190053079:AAFDXvxPKUSFHDNJ4lZ5lozKht66S7xfIEM"
SHEET_ID = "1_2d_WK8zm7JQaVE8Hg5HcYMO9JZR5ufmz9NMbnF4GUo"

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Подключение к Google Таблице
def get_sheet():
    try:
        creds_json = os.environ.get("GOOGLE_CREDENTIALS")
        if not creds_json:
            logger.error("GOOGLE_CREDENTIALS не найден")
            return None
        creds_dict = json.loads(creds_json)
        scopes = ["https://www.googleapis.com/auth/spreadsheets"]
        creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
        client = gspread.authorize(creds)
        sheet = client.open_by_key(SHEET_ID).sheet1
        return sheet
    except Exception as e:
        logger.error(f"Ошибка подключения к таблице: {e}")
        return None

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    text = update.message.text
    user = update.message.from_user
    username = user.username or user.first_name or "Неизвестный"

    if "#отчет" in text.lower() or "#отчёт" in text.lower():
        match = re.search(r'Всего[:\s]*(\d+)', text, re.IGNORECASE)
        
        if match:
            revenue = int(match.group(1))
            
            # Записываем в таблицу
            sheet = get_sheet()
            if sheet:
                from datetime import datetime
                now = datetime.now().strftime("%d.%m.%Y %H:%M")
                sheet.append_row([now, revenue, username, text])
                logger.info(f"Записано в таблицу: {revenue} от {username}")
            
            reply = (
                f"✅ Отчёт принят!\n"
                f"Выручка: {revenue:,} ₽\n"
                f"От: {username}\n"
                f"Записано в таблицу"
            )
            await update.message.reply_text(reply)
        else:
            await update.message.reply_text(
                "❌ Не нашёл сумму выручки.\n"
                "Нужна строка вида: Всего: 23270"
            )

async def main():
    application = Application.builder().token(TOKEN).build()
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    logger.info("Бот запущен...")
    await application.initialize()
    await application.start()
    await application.updater.start_polling(allowed_updates=Update.ALL_TYPES)
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
