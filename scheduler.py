from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime, timedelta
from database import get_pending_reminders, mark_reminded
from handlers import ADMIN_CHAT_IDS

async def send_reminders(context):
    reminders = get_pending_reminders()
    for booking_id, user_id, service, time in reminders:
        service_names = {'manicure': 'Маникюр', 'pedicure': 'Педикюр', 'combo': 'Комбо'}
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    f"🔔 Напоминание!\n\n"
                    f"Завтра в {time} у вас запись на {service_names.get(service, service)}.\n\n"
                    f"📍 Адрес: г. Мытищи, ул. Силикатная, 49к3\n"
                    f"📱 Мастер: +7 (926) 373-90-44\n\n"
                    f"Хотите отменить или перенести? Нажмите /мои_записи"
                )
            )
            mark_reminded(booking_id)
        except Exception as e:
            print(f"Не удалось отправить напоминание {user_id}: {e}")

def setup_scheduler(app):
    scheduler = AsyncIOScheduler(timezone="Europe/Moscow")
    scheduler.add_job(send_reminders, 'interval', hours=6, args=[app])
    scheduler.start()
