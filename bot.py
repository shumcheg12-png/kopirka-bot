import os
import re
import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# Вставь сюда свой токен
TOKEN = "9190053079:AAFDXvxPKUSFHDNJ4lZ5lozKht66S7xfIEM"

# Включаем логирование
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает входящие сообщения"""
    if not update.message or not update.message.text:
        return

    text = update.message.text
    user = update.message.from_user
    username = user.username or user.first_name or "Неизвестный"

    # Проверяем, есть ли в сообщении #отчет
    if "#отчет" in text.lower() or "#отчёт" in text.lower():
        # Ищем строку "Всего: 12345" или "Всего 12345"
        match = re.search(r'Всего[:\s]*(\d+)', text, re.IGNORECASE)
        
        if match:
            revenue = int(match.group(1))
            
            # Формируем ответ
            reply = (
                f"✅ Отчёт принят!\n"
                f"Выручка: {revenue:,} ₽\n"
                f"От: {username}"
            )
            
            await update.message.reply_text(reply)
            logger.info(f"Принят отчёт от {username}: {revenue} ₽")
        else:
            await update.message.reply_text(
                "❌ Не нашёл сумму выручки в отчёте.\n"
                "Убедись, что есть строка вида: Всего: 23270"
            )

def main():
    """Запуск бота"""
    application = Application.builder().token(TOKEN).build()
    
    # Обрабатываем все текстовые сообщения
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    logger.info("Бот запущен...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
