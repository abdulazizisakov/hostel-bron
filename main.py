from telegram.ext import (
    Updater,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    CallbackQueryHandler,
    Filters,
)

from config import settings, RegisterStates, BookingStates
from handlers import (
    start,
    start_register,
    set_full_name,
    set_photo,
    set_phone,
    cancel_register,
    start_booking,
    set_room_type,
    set_check_in,
    set_nights,
    confirm_booking,
    cancel_booking_callback,
)


def main() -> None:
    updater = Updater(settings.TOKEN)
    dispatcher = updater.dispatcher

    dispatcher.add_handler(CommandHandler("start", start))

    register_conv = ConversationHandler(
        entry_points=[
            MessageHandler(
                Filters.text("Ro'yxatdan o'tish") & ~Filters.command,
                start_register,
            )
        ],
        states={
            RegisterStates.FULL_NAME: [
                MessageHandler(
                    Filters.text & ~Filters.text("Bekor qilish") & ~Filters.command,
                    set_full_name,
                )
            ],
            RegisterStates.PHOTO: [
                MessageHandler(Filters.photo, set_photo),
                MessageHandler(
                    Filters.text & ~Filters.text("Bekor qilish") & ~Filters.command,
                    lambda update, context: (
                        update.message.reply_text("Iltimos, rasm yuboring:"),
                        RegisterStates.PHOTO,
                    )[1],
                ),
            ],
            RegisterStates.PHONE: [
                MessageHandler(
                    (Filters.contact | Filters.text)
                    & ~Filters.text("Bekor qilish")
                    & ~Filters.command,
                    set_phone,
                )
            ],
        },
        fallbacks=[
            MessageHandler(
                Filters.text("Bekor qilish") & ~Filters.command,
                cancel_register,
            )
        ],
        allow_reentry=True,
    )

    booking_conv = ConversationHandler(
        entry_points=[
            MessageHandler(
                Filters.text("Xona bron qilish") & ~Filters.command,
                start_booking,
            )
        ],
        states={
            BookingStates.ROOM_TYPE: [
                MessageHandler(
                    Filters.text & ~Filters.text("Bekor qilish") & ~Filters.command,
                    set_room_type,
                )
            ],
            BookingStates.CHECK_IN: [
                MessageHandler(
                    Filters.text & ~Filters.text("Bekor qilish") & ~Filters.command,
                    set_check_in,
                )
            ],
            BookingStates.NIGHTS: [
                MessageHandler(
                    Filters.text & ~Filters.text("Bekor qilish") & ~Filters.command,
                    set_nights,
                )
            ],
            BookingStates.CONFIRM: [
                CallbackQueryHandler(
                    confirm_booking, pattern="^booking:confirm$"
                ),
                CallbackQueryHandler(
                    cancel_booking_callback, pattern="^booking:cancel$"
                ),
            ],
        },
        fallbacks=[
            MessageHandler(
                Filters.text("Bekor qilish") & ~Filters.command,
                cancel_register,
            )
        ],
        allow_reentry=True,
    )

    dispatcher.add_handler(register_conv)
    dispatcher.add_handler(booking_conv)

    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()