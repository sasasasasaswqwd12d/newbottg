from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💅 Записаться", callback_data='book')],
        [InlineKeyboardButton("📸 Работы", callback_data='portfolio')],
        [InlineKeyboardButton("🎁 Акции", callback_data='promos')],
        [InlineKeyboardButton("📞 Контакты", callback_data='contact')],
        [InlineKeyboardButton("👤 Мои записи", callback_data='my_bookings')],
        [InlineKeyboardButton("💎 Бонусы", callback_data='bonuses')],
    ])

def service_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Маникюр – 1500₽", callback_data='manicure')],
        [InlineKeyboardButton("Педикюр – 1500₽", callback_data='pedicure')],
        [InlineKeyboardButton("Комбо – 2500₽", callback_data='combo')],
        [InlineKeyboardButton("⬅️ Назад", callback_data='back_to_menu')],
    ])

def contact_menu(phone, address):
    # Убедимся, что номер — только цифры, начинается с 7
    clean_phone = re.sub(r'\D', '', str(phone))  # удаляем всё, кроме цифр
    if clean_phone.startswith('8'):
        clean_phone = '7' + clean_phone[1:]
    elif not clean_phone.startswith('7'):
        clean_phone = '7' + clean_phone  # если совсем без кода

    tel_url = f"tel:+{clean_phone}"

    # Экранируем адрес для URL
    encoded_address = urllib.parse.quote(address)

    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📱 Позвонить", url=tel_url)],
        [InlineKeyboardButton("📍 Адрес", url=f"https://yandex.ru/maps/?text={encoded_address}")],
        [InlineKeyboardButton("⬅️ Назад", callback_data='back_to_menu')],
    ])

def promo_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎂 День рождения — скидка 20%!", callback_data='promo_bday')],
        [InlineKeyboardButton("👯 Приведи друга — 300₽", callback_data='promo_friend')],
        [InlineKeyboardButton("⬅️ Назад", callback_data='back_to_menu')],
    ])

def admin_panel():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📥 Новые заявки", callback_data='admin_pending')],
        [InlineKeyboardButton("📸 Добавить фото", callback_data='admin_addphoto')],
        [InlineKeyboardButton("📊 Статистика", callback_data='admin_stats')],
        [InlineKeyboardButton("⬅️ В меню", callback_data='back_to_menu')],
    ])

def review_rating_keyboard(booking_id):
    buttons = [
        [InlineKeyboardButton("⭐️", callback_data=f'review_{booking_id}_1'),
         InlineKeyboardButton("⭐️⭐️", callback_data=f'review_{booking_id}_2'),
         InlineKeyboardButton("⭐️⭐️⭐️", callback_data=f'review_{booking_id}_3')],
        [InlineKeyboardButton("⭐️⭐️⭐️⭐️", callback_data=f'review_{booking_id}_4'),
         InlineKeyboardButton("⭐️⭐️⭐️⭐️⭐️", callback_data=f'review_{booking_id}_5')],
    ]
    return InlineKeyboardMarkup(buttons)
