import sqlite3
from datetime import datetime, timedelta

def init_db():
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()

    # Записи
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            service TEXT,
            date TEXT,
            time TEXT,
            status TEXT DEFAULT 'pending',
            created_at TEXT,
            reminded BOOLEAN DEFAULT 0
        )
    ''')

    # Отзывы
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            booking_id INTEGER,
            rating INTEGER,
            comment TEXT,
            created_at TEXT
        )
    ''')

    # Бонусы
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bonuses (
            user_id INTEGER PRIMARY KEY,
            points INTEGER DEFAULT 0,
            updated_at TEXT
        )
    ''')

    # Фото
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service TEXT,
            file_id TEXT
        )
    ''')

    # Слоты (для проверки занятости)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS time_slots (
            date TEXT,
            time TEXT,
            is_booked BOOLEAN DEFAULT 0,
            PRIMARY KEY (date, time)
        )
    ''')

    conn.commit()
    conn.close()

def add_booking(user_id, username, service, date, time):
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO bookings (user_id, username, service, date, time, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user_id, username or f"user_{user_id}", service, date, time, datetime.now().isoformat()))
    booking_id = cursor.lastrowid

    # Забронировать слот
    cursor.execute('''
        INSERT OR REPLACE INTO time_slots (date, time, is_booked)
        VALUES (?, ?, 1)
    ''', (date, time))

    conn.commit()
    conn.close()
    return booking_id

def get_user_bookings(user_id, statuses=None):
    if statuses is None:
        statuses = ['confirmed']
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, service, date, time, status FROM bookings
        WHERE user_id = ? AND status IN ({})
    '''.format(','.join('?' * len(statuses))), (user_id,) + tuple(statuses))
    rows = cursor.fetchall()
    conn.close()
    return rows

def cancel_booking(booking_id):
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    cursor.execute("SELECT date, time FROM bookings WHERE id = ?", (booking_id,))
    row = cursor.fetchone()
    if row:
        date, time = row
        cursor.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (booking_id,))
        cursor.execute("UPDATE time_slots SET is_booked = 0 WHERE date = ? AND time = ?", (date, time))
    conn.commit()
    conn.close()

def reschedule_booking(booking_id, new_date, new_time):
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    # Освободить старый слот
    cursor.execute("SELECT date, time FROM bookings WHERE id = ?", (booking_id,))
    old = cursor.fetchone()
    if old:
        cursor.execute("UPDATE time_slots SET is_booked = 0 WHERE date = ? AND time = ?", old)
    # Забронировать новый
    cursor.execute("UPDATE time_slots SET is_booked = 1 WHERE date = ? AND time = ?", (new_date, new_time))
    cursor.execute("INSERT OR IGNORE INTO time_slots (date, time, is_booked) VALUES (?, ?, 1)", (new_date, new_time))
    cursor.execute("UPDATE bookings SET date = ?, time = ?, status = 'confirmed' WHERE id = ?", (new_date, new_time, booking_id))
    conn.commit()
    conn.close()

def is_slot_booked(date, time):
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    cursor.execute("SELECT is_booked FROM time_slots WHERE date = ? AND time = ?", (date, time))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else False

def add_photo(service, file_id):
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO photos (service, file_id) VALUES (?, ?)", (service, file_id))
    conn.commit()
    conn.close()

def get_photos(service):
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    cursor.execute("SELECT file_id FROM photos WHERE service = ?", (service,))
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def add_bonus(user_id):
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO bonuses (user_id, points, updated_at) VALUES (?, 1, ?) ON CONFLICT(user_id) DO UPDATE SET points = points + 1, updated_at = ?", (user_id, datetime.now().isoformat(), datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_bonus_points(user_id):
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    cursor.execute("SELECT points FROM bonuses WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0

def mark_reminded(booking_id):
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE bookings SET reminded = 1 WHERE id = ?", (booking_id,))
    conn.commit()
    conn.close()

def get_pending_reminders():
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    tomorrow = (datetime.now().date() + timedelta(days=1)).isoformat()
    cursor.execute("SELECT id, user_id, service, time FROM bookings WHERE date = ? AND status = 'confirmed' AND reminded = 0", (tomorrow,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def add_review(user_id, booking_id, rating, comment=""):
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO reviews (user_id, booking_id, rating, comment, created_at) VALUES (?, ?, ?, ?, ?)", (user_id, booking_id, rating, comment, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_booking_by_id(booking_id):
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,))
    row = cursor.fetchone()
    conn.close()
    return row

def confirm_booking(booking_id):
    conn = sqlite3.connect('manicure.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE bookings SET status = 'confirmed' WHERE id = ?", (booking_id,))
    conn.commit()
    conn.close()
