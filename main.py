import os
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ConversationHandler
from dotenv import load_dotenv
from database import init_db
from handlers import (
    start, button_handler, handle_date, handle_time,
    handle_photo, handle_photo_service,
    cmd_my_bookings, cmd_cancel, cmd_reschedule, cmd_addphoto, cmd_admin,
    CHOOSING_SERVICE, CHOOSING_DATE, CHOOSING_TIME, ADDING_PHOTO
)
from scheduler import setup_scheduler

load_dotenv()
init_db()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN не задан")

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(button_handler, pattern='^book$'),
            CommandHandler("addphoto", cmd_addphoto)
        ],
        states={
            CHOOSING_DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_date)],
            CHOOSING_TIME: [CallbackQueryHandler(handle_time)],
            ADDING_PHOTO: [
                MessageHandler(filters.PHOTO, handle_photo),
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_photo_service)
            ]
        },
        fallbacks=[CommandHandler("start", start)]
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("my_bookings", cmd_my_bookings))
    app.add_handler(CommandHandler("cancel", cmd_cancel))
    app.add_handler(CommandHandler("reschedule", cmd_reschedule))
    app.add_handler(CommandHandler("addphoto", cmd_addphoto))
    app.add_handler(CommandHandler("admin", cmd_admin))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(conv_handler)

    setup_scheduler(app)

    print("✅ Бот запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()
