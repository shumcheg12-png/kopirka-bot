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

def get_sheet():
    try:
        creds_json = os.environ.get("GOOGLE_CREDENTIALS")
        if not creds_json:
            return None, "Переменная GOOGLE_CREDENTIALS не найдена"
        creds_dict = json.loads(creds_json)
        scopes = ["https://www.googleapis.com/auth/spreadsheets"]
        creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
        client = gspread.authorize(creds)
        sheet = client.open_by_key(SHEET_ID).sheet1
        return sheet, None
    except Exception as e:
        return None, str(e)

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
            
            sheet, error = get_sheet()
            sheet_status = ""
            
            if sheet:
                try:
                    from datetime import datetime
                    now = datetime.now().strftime("%d.%m.%Y %H:%M")
                    sheet.append_row([now, revenue, username, text])
                    sheet_status = "\n✅ Записано в таблицу"
                except Exception as e:
                    sheet_status = f"\n❌ Ошибка записи: {e}"
            else:
                sheet_status = f"\n❌ Не подключился к таблице: {error}"
            
            reply = (
                f"✅ Отчёт принят!\n"
                f"Выручка: {revenue:,} ₽\n"
                f"От: {username}"
                f"{sheet_status}"
            )
            await update.message.reply_text(reply)
            logger.info(f"Принят отчёт от {username}: {revenue} ₽")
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
