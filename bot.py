import os
import re
import logging
import asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

TOKEN = "9190053079:AAFDXvxPKUSFHDNJ4lZ5lozKht66S7xfIEM"

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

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
            reply = (
                f"✅ Отчёт принят!\n"
                f"Выручка: {revenue:,} ₽\n"
                f"От: {username}"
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
    
    # Держим бота запущенным
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
