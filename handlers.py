import os
import re
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ContextTypes, ConversationHandler
from dotenv import load_dotenv
from database import (
    add_booking, get_user_bookings, cancel_booking, reschedule_booking,
    is_slot_booked, add_photo, get_photos, add_bonus, get_bonus_points,
    confirm_booking, get_booking_by_id, add_review
)
from keyboards import (
    main_menu, service_menu, contact_menu, promo_menu, admin_panel,
    review_rating_keyboard
)

load_dotenv()

admin_ids_raw = os.getenv("ADMIN_CHAT_ID", "")
ADMIN_CHAT_IDS = [int(x.strip()) for x in admin_ids_raw.split(",") if x.strip().isdigit()]
MASTER_PHONE = os.getenv("MASTER_PHONE", "89263739044")
ADDRESS = os.getenv("ADDRESS", "г. Мытищи, ул. Силикатная, д. 49, корп. 3")

# Состояния для ConversationHandler
CHOOSING_SERVICE, CHOOSING_DATE, CHOOSING_TIME, ADDING_PHOTO = range(4)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✨ Добро пожаловать в салон красоты!\nВыберите действие:", reply_markup=main_menu())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user = update.effective_user

    if data == 'book':
        await query.edit_message_text("Выберите услугу:", reply_markup=service_menu())
    elif data in ['manicure', 'pedicure', 'combo']:
        context.user_data['service'] = data
        await query.edit_message_text("Напишите дату в формате ДД.ММ (например, 15.04):")
        return CHOOSING_DATE
    elif data == 'portfolio':
        all_photos = get_photos('manicure') + get_photos('pedicure') + get_photos('combo')
        if all_photos:
            await context.bot.send_media_group(chat_id=update.effective_chat.id, media=[{"type": "photo", "media": fid} for fid in all_photos[:10]])
        else:
            await query.edit_message_text("📸 Пока нет работ.")
    elif data == 'contact':
        await query.edit_message_text("Как с нами связаться:", reply_markup=contact_menu(MASTER_PHONE, ADDRESS))
    elif data == 'promos':
        await query.edit_message_text("🎁 Текущие акции:", reply_markup=promo_menu())
    elif data == 'my_bookings':
        bookings = get_user_bookings(user.id)
        if not bookings:
            await query.edit_message_text("У вас нет активных записей.")
        else:
            text = "Ваши записи:\n\n"
            for bid, service, date, time, status in bookings:
                s = {'manicure': 'Маникюр', 'pedicure': 'Педикюр', 'combo': 'Комбо'}.get(service, service)
                text += f"ID: #{bid} | {s} | {date} в {time}\n"
            await query.edit_message_text(text + "\nИспользуйте /отменить [ID] или /перенести [ID]")
    elif data == 'bonuses':
        points = get_bonus_points(user.id)
        next = 5 - (points % 5) if points % 5 != 0 else 5
        await query.edit_message_text(f"💎 Ваши бонусы: {points} баллов\nДо скидки: {next} визитов!")
    elif data == 'back_to_menu':
        await query.edit_message_text("Выберите действие:", reply_markup=main_menu())
    elif data.startswith('admin_'):
        if user.id not in ADMIN_CHAT_IDS:
            await query.edit_message_text("Доступ запрещён.")
            return
        if data == 'admin_panel':
            await query.edit_message_text("Админ-панель:", reply_markup=admin_panel())
        elif data == 'admin_addphoto':
            await query.edit_message_text("Отправьте фото и укажите услугу (manicure/pedicure/combo):")
            return ADDING_PHOTO
    elif data.startswith('approve_'):
        bid = int(data.split('_')[1])
        confirm_booking(bid)
        add_bonus(get_booking_by_id(bid)[1])  # начислить бонус
        await query.edit_message_text("✅ Запись подтверждена! Бонус начислен.")
    elif data.startswith('reject_'):
        bid = int(data.split('_')[1])
        # (можно реализовать отмену, но пока просто статус)
        await query.edit_message_text("❌ Заявка отклонена.")
    elif data.startswith('review_'):
        parts = data.split('_')
        booking_id, rating = parts[1], int(parts[2])
        add_review(user.id, booking_id, rating)
        await query.edit_message_text("Спасибо за отзыв! ❤️")
    else:
        await query.edit_message_text("Неизвестная команда.")

    return ConversationHandler.END

async def handle_date(update: Update, context: ContextTypes.DEFAULT_TYPE):
    date_str = update.message.text.strip()
    if not re.match(r'^\d{1,2}\.\d{1,2}$', date_str):
        await update.message.reply_text("❌ Неверный формат. Введите ДД.ММ (например, 15.04):")
        return CHOOSING_DATE
    day, month = map(int, date_str.split('.'))
    try:
        date_obj = datetime(datetime.now().year, month, day)
        if date_obj.date() < datetime.now().date():
            await update.message.reply_text("❌ Нельзя выбрать прошедшую дату. Введите новую:")
            return CHOOSING_DATE
    except ValueError:
        await update.message.reply_text("❌ Неверная дата. Введите ДД.ММ:")
        return CHOOSING_DATE
    context.user_data['date'] = date_obj.date().isoformat()
    await update.message.reply_text("Выберите время:", reply_markup=time_slots_keyboard(date_obj.date().isoformat()))
    return CHOOSING_TIME

def time_slots_keyboard(date):
    from database import is_slot_booked
    times = ["09:00", "10:00", "11:00", "12:00", "13:00", "15:00", "16:00", "17:00"]
    buttons = []
    for t in times:
        if is_slot_booked(date, t):
            buttons.append([InlineKeyboardButton(f"❌ {t}", callback_data='busy')])
        else:
            buttons.append([InlineKeyboardButton(f"✅ {t}", callback_data=f'time_{t}')])
    buttons.append([InlineKeyboardButton("⬅️ Назад", callback_data='book')])
    return InlineKeyboardMarkup(buttons)

async def handle_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == 'busy':
        await query.edit_message_text("Это время занято. Выберите другое:")
        return CHOOSING_TIME
    time = query.data.replace('time_', '')
    service = context.user_data.get('service')
    date = context.user_data.get('date')
    user = query.from_user
    if not service or not date:
        await query.edit_message_text("Ошибка. Начните сначала.", reply_markup=main_menu())
        return ConversationHandler.END
    booking_id = add_booking(user.id, user.username, service, date, time)
    service_names = {'manicure': 'Маникюр', 'pedicure': 'Педикюр', 'combo': 'Комбо'}
    for admin_id in ADMIN_CHAT_IDS:
        try:
            await context.bot.send_message(
                chat_id=admin_id,
                text=f"🔔 Новая заявка!\n@{user.username or user.id}\n{service_names[service]}\n{date} в {time}",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("✅", callback_data=f'approve_{booking_id}'),
                     InlineKeyboardButton("❌", callback_data=f'reject_{booking_id}')]
                ])
            )
        except:
            pass
    await query.edit_message_text("✅ Заявка отправлена! Ожидайте подтверждения.")
    return ConversationHandler.END

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id not in ADMIN_CHAT_IDS:
        return
    if update.message.photo:
        file_id = update.message.photo[-1].file_id
        context.user_data['photo_file_id'] = file_id
        await update.message.reply_text("Теперь напишите услугу (manicure/pedicure/combo):")
        return ADDING_PHOTO
    return ConversationHandler.END

async def handle_photo_service(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id not in ADMIN_CHAT_IDS:
        return
    service = update.message.text.strip().lower()
    if service not in ['manicure', 'pedicure', 'combo']:
        await update.message.reply_text("Неверная услуга. Попробуйте снова: /addphoto")
        return ConversationHandler.END
    file_id = context.user_data.get('photo_file_id')
    if file_id:
        add_photo(service, file_id)
        await update.message.reply_text("✅ Фото добавлено!")
    return ConversationHandler.END

# Команды
async def cmd_my_bookings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await button_handler(update, context)

async def cmd_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Используйте: /отменить [ID_записи]")
        return
    try:
        bid = int(context.args[0])
        booking = get_booking_by_id(bid)
        if not booking or booking[1] != update.effective_user.id:
            await update.message.reply_text("Запись не найдена.")
            return
        cancel_booking(bid)
        await update.message.reply_text(f"Запись #{bid} отменена.")
    except:
        await update.message.reply_text("Ошибка. Проверьте ID.")

async def cmd_reschedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Функция переноса пока в разработке. Пишите админу: /start → Контакты.")

async def cmd_addphoto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_CHAT_IDS:
        return
    await update.message.reply_text("Отправьте фото:")
    return ADDING_PHOTO

async def cmd_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_CHAT_IDS:
        return
    await update.message.reply_text("Админ-панель:", reply_markup=admin_panel())
