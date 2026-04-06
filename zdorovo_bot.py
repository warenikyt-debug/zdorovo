import os
import logging
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# ⚠️ ВСТАВЬТЕ СВОЙ ТОКЕН ОТ BOTFATHER
BOT_TOKEN = "8733414192:AAGaE7dCIFE6Iyx5ys1vIs8GjBdA-LeuKHQ"

# ID администратора (ваш Telegram ID, чтобы получать заявки)
# Узнать можно у бота @userinfobot
ADMIN_CHAT_ID = 123456789  # Вставьте свой ID

# Клавиатура главного меню
main_keyboard = ReplyKeyboardMarkup(
    [
        ["🍱 Меню", "📍 Локации"],
        ["📞 Контакты", "ℹ️ О проекте"],
        ["📝 Оставить заявку"]
    ],
    resize_keyboard=True
)

async def start(update: Update, context):
    """Обработчик команды /start"""
    await update.message.reply_text(
        "🥑 *Zdorovo — полезные автоматы в ХМАО!*\n\n"
        "Я помогу вам найти ближайший автомат, "
        "расскажу о меню и приму заявку на установку.\n\n"
        "Выберите действие:",
        parse_mode="Markdown",
        reply_markup=main_keyboard
    )

async def menu(update: Update, context):
    """Показать меню"""
    menu_text = (
        "🍱 *Наше меню:*\n\n"
        "🥜 *Ореховые миксы* — 150 ₽\n"
        "   Миндаль, кешью, пекан, клюква\n\n"
        "💪 *Протеиновый батончик* — 120 ₽\n"
        "   20 г белка, без сахара\n\n"
        "🥑 *Сэндвич с киноа и авокадо* — 220 ₽\n"
        "   Цельнозерновой хлеб, свежие овощи\n\n"
        "🍵 *Матча / Комбуча* — 180 ₽\n"
        "   Натуральный заряд без сахара"
    )
    await update.message.reply_text(menu_text, parse_mode="Markdown")

async def locations(update: Update, context):
    """Показать локации с кнопками"""
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🗺️ Ханты-Мансийск", callback_data="khanty")],
        [InlineKeyboardButton("🏙️ Сургут", callback_data="surgut")],
        [InlineKeyboardButton("🏢 Нижневартовск", callback_data="nzhvart")]
    ])
    await update.message.reply_text(
        "📍 *Выберите город:*",
        parse_mode="Markdown",
        reply_markup=keyboard
    )

async def location_callback(update: Update, context):
    """Обработка нажатия на кнопку города"""
    query = update.callback_query
    await query.answer()
    
    locations_data = {
        "khanty": "📍 *Ханты-Мансийск:*\n• ул. Чехова, 16 (ЮГУ, главный корпус)\n• ул. Мира, 9 (БЦ «Югорский»)\n• Фитнес-клуб «Северный»",
        "surgut": "📍 *Сургут:*\n• пр. Ленина, 67 (ТРЦ «Сургут Сити») — открытие 2025 г.",
        "nzhvart": "📍 *Нижневартовск:*\n• ул. Дружбы Народов, 22 — скоро"
    }
    
    await query.edit_message_text(
        locations_data.get(query.data, "Город не найден"),
        parse_mode="Markdown"
    )

async def contacts(update: Update, context):
    """Показать контакты"""
    await update.message.reply_text(
        "📞 *Наши контакты:*\n\n"
        "📧 Email: hello@zdorovo.ru\n"
        "📱 Телефон: +7 (982) 123-45-67\n"
        "💬 Telegram: @mikhail_zdorovo\n\n"
        "🕒 Работаем для вас 24/7!",
        parse_mode="Markdown"
    )

async def about(update: Update, context):
    """О проекте"""
    await update.message.reply_text(
        "🥑 *О проекте Zdorovo*\n\n"
        "Мы создаём сеть умных вендинговых автоматов с полезной едой в ХМАО.\n\n"
        "✨ *Наши принципы:*\n"
        "• 100% натуральные продукты\n"
        "• Без сахара и консервантов\n"
        "• Удобная оплата (карта, Apple Pay)\n"
        "• Доступ 24/7\n\n"
        "Проект основан Михаилом, студентом ЮГУ.",
        parse_mode="Markdown"
    )

async def order(update: Update, context):
    """Заявка на установку"""
    await update.message.reply_text(
        "📝 *Оставьте заявку на установку автомата*\n\n"
        "Напишите в одном сообщении:\n"
        "1️⃣ Ваше имя\n"
        "2️⃣ Название организации\n"
        "3️⃣ Адрес\n"
        "4️⃣ Удобное время для связи\n\n"
        "Пример:\n"
        "«Иван, БЦ Плаза, ул. Ленина 15, позвоньте с 10 до 18»",
        parse_mode="Markdown"
    )
    # Сохраняем состояние, что пользователь в режиме заявки
    context.user_data['awaiting_order'] = True

async def handle_message(update: Update, context):
    """Обработка текстовых сообщений"""
    text = update.message.text
    
    # Проверяем, ждём ли мы заявку от пользователя
    if context.user_data.get('awaiting_order'):
        # Отправляем заявку администратору
        user = update.effective_user
        order_text = (
            f"📋 *Новая заявка!*\n\n"
            f"👤 От: {user.first_name} (@{user.username})\n"
            f"📝 Текст: {text}"
        )
        await context.bot.send_message(
            chat_id=ADMIN_CHAT_ID,
            text=order_text,
            parse_mode="Markdown"
        )
        await update.message.reply_text(
            "✅ Спасибо! Ваша заявка отправлена. "
            "Мы свяжемся с вами в ближайшее время."
        )
        context.user_data['awaiting_order'] = False
        return
    
    # Если не заявка — показываем главное меню
    await update.message.reply_text(
        "Используйте кнопки меню для навигации 👇",
        reply_markup=main_keyboard
    )

def main():
    """Запуск бота"""
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Команды
    app.add_handler(CommandHandler("start", start))
    
    # Обработчики кнопок (текст)
    app.add_handler(MessageHandler(filters.Text("🍱 Меню"), menu))
    app.add_handler(MessageHandler(filters.Text("📍 Локации"), locations))
    app.add_handler(MessageHandler(filters.Text("📞 Контакты"), contacts))
    app.add_handler(MessageHandler(filters.Text("ℹ️ О проекте"), about))
    app.add_handler(MessageHandler(filters.Text("📝 Оставить заявку"), order))
    
    # Обработчик inline-кнопок (города)
    app.add_handler(CallbackQueryHandler(location_callback))
    
    # Обработчик текстовых сообщений
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("🤖 Бот запущен!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()