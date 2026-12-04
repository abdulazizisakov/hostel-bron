from datetime import datetime
from telegram import (
    Update,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardRemove,
)
from telegram.ext import CallbackContext, ConversationHandler

from config import ROOM_PRICES, BookingStates, RegisterStates

START_KEYBOARD = ReplyKeyboardMarkup(
    [[KeyboardButton("Ro'yxatdan o'tish")]],
    resize_keyboard=True,
)

BOOKING_MENU_KEYBOARD = ReplyKeyboardMarkup(
    [[KeyboardButton("Xona bron qilish")]],
    resize_keyboard=True,
)

CANCEL_KEYBOARD = ReplyKeyboardMarkup(
    [[KeyboardButton("Bekor qilish")]],
    resize_keyboard=True,
)


def start(update: Update, context: CallbackContext) -> None:
    if context.user_data.get("registered"):
        full_name = context.user_data.get("full_name", "")
        update.message.reply_text(
            f"Xush kelibsiz, {full_name}!\nXona bron qilish uchun tugmani bosing.",
            reply_markup=BOOKING_MENU_KEYBOARD,
        )
    else:
        update.message.reply_text(
            "Salom! Botdan foydalanish uchun avval ro'yxatdan o'ting.",
            reply_markup=START_KEYBOARD,
        )


def start_register(update: Update, context: CallbackContext) -> int:
    context.user_data.clear()
    update.message.reply_text(
        "Ism va familiyangizni kiriting:",
        reply_markup=CANCEL_KEYBOARD,
    )
    return RegisterStates.FULL_NAME


def set_full_name(update: Update, context: CallbackContext) -> int:
    full_name = update.message.text.strip().title()
    if len(full_name.split()) < 2 or len(full_name) < 4:
        update.message.reply_text(
            "Iltimos, ism va familiyani to'liq kiriting (masalan: Ali Valiyev):"
        )
        return RegisterStates.FULL_NAME

    context.user_data["full_name"] = full_name
    update.message.reply_text("Endi rasmingizni yuboring:")
    return RegisterStates.PHOTO


def set_photo(update: Update, context: CallbackContext) -> int:
    context.user_data["photo_file_id"] = update.message.photo[-1].file_id
    phone_keyboard = ReplyKeyboardMarkup(
        [
            [KeyboardButton("Telefon raqamni yuborish", request_contact=True)],
            [KeyboardButton("Bekor qilish")],
        ],
        resize_keyboard=True,
    )
    update.message.reply_text(
        "Telefon raqamingizni yuboring:",
        reply_markup=phone_keyboard,
    )
    return RegisterStates.PHONE


def set_phone(update: Update, context: CallbackContext) -> int:
    if update.message.contact:
        phone = update.message.contact.phone_number
    else:
        phone = update.message.text.strip()

    context.user_data["phone"] = phone
    context.user_data["registered"] = True

    caption = (
        "Ro'yxatdan o'tish yakunlandi!\n\n"
        f"• Ism-familiya: {context.user_data['full_name']}\n"
        f"• Telefon: {phone}"
    )
    update.message.reply_photo(
        photo=context.user_data["photo_file_id"],
        caption=caption,
        reply_markup=BOOKING_MENU_KEYBOARD,
    )
    return ConversationHandler.END


def cancel_register(update: Update, context: CallbackContext) -> int:
    context.user_data.pop("booking", None)
    kb = BOOKING_MENU_KEYBOARD if context.user_data.get("registered") else START_KEYBOARD
    update.message.reply_text(
        "Jarayon bekor qilindi.",
        reply_markup=kb,
    )
    return ConversationHandler.END


def start_booking(update: Update, context: CallbackContext) -> int:
    if not context.user_data.get("registered"):
        update.message.reply_text(
            "Avval ro'yxatdan o'tishingiz kerak.",
            reply_markup=START_KEYBOARD,
        )
        return ConversationHandler.END

    room_keyboard = ReplyKeyboardMarkup(
        [
            [KeyboardButton("Standart"), KeyboardButton("Lyuks"), KeyboardButton("Oilaviy")],
            [KeyboardButton("Bekor qilish")],
        ],
        resize_keyboard=True,
    )
    update.message.reply_text(
        "Xona turini tanlang:",
        reply_markup=room_keyboard,
    )
    return BookingStates.ROOM_TYPE


def set_room_type(update: Update, context: CallbackContext) -> int:
    room = update.message.text.strip()
    if room not in ROOM_PRICES:
        update.message.reply_text(
            "Iltimos, tugmalardan birini tanlang: Standart, Lyuks yoki Oilaviy."
        )
        return BookingStates.ROOM_TYPE

    context.user_data["booking"] = {
        "room_type": room,
        "price_per_night": ROOM_PRICES[room],
    }
    update.message.reply_text(
        "Kirish sanasini kiriting (YYYY-MM-DD, masalan: 2026-12-10):",
        reply_markup=CANCEL_KEYBOARD,
    )
    return BookingStates.CHECK_IN


def set_check_in(update: Update, context: CallbackContext) -> int:
    raw_date = update.message.text.strip()
    try:
        parsed_date = datetime.strptime(raw_date, "%Y-%m-%d").date()
    except ValueError:
        update.message.reply_text(
            "Sana noto'g'ri formatda. Masalan, 2026-12-10 ko'rinishida kiriting:"
        )
        return BookingStates.CHECK_IN

    context.user_data["booking"]["check_in"] = parsed_date.isoformat()
    update.message.reply_text("Nechta kecha qolasiz? (1 dan 30 gacha son kiriting):")
    return BookingStates.NIGHTS


def set_nights(update: Update, context: CallbackContext) -> int:
    raw_nights = update.message.text.strip()
    if not raw_nights.isdigit() or not (1 <= int(raw_nights) <= 30):
        update.message.reply_text("Iltimos, 1 dan 30 gacha butun son kiriting:")
        return BookingStates.NIGHTS

    nights = int(raw_nights)
    booking = context.user_data["booking"]
    booking["nights"] = nights
    booking["total_price"] = booking["price_per_night"] * nights

    summary = (
        "Bron ma'lumotlarini tekshiring:\n\n"
        f"• Mehmon: {context.user_data.get('full_name')}\n"
        f"• Telefon: {context.user_data.get('phone')}\n"
        f"• Xona: {booking['room_type']} ({booking['price_per_night']:,} so'm / kecha)\n"
        f"• Kirish sanasi: {booking['check_in']}\n"
        f"• Kechalar soni: {booking['nights']}\n"
        f"• Jami summa: {booking['total_price']:,} so'm"
    )

    update.message.reply_text("Ma'lumotlar:", reply_markup=ReplyKeyboardRemove())
    update.message.reply_photo(
        photo=context.user_data["photo_file_id"],
        caption=summary,
        reply_markup=InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("Tasdiqlash", callback_data="booking:confirm"),
                    InlineKeyboardButton("Bekor qilish", callback_data="booking:cancel"),
                ]
            ]
        ),
    )
    return BookingStates.CONFIRM


def confirm_booking(update: Update, context: CallbackContext) -> int:
    query = update.callback_query
    query.answer()

    context.user_data.pop("booking", None)
    query.edit_message_caption(
        caption=f"{query.message.caption}\n\nHolat: Tasdiqlandi!"
    )
    query.message.reply_text(
        "Yana xona bron qilishingiz mumkin:",
        reply_markup=BOOKING_MENU_KEYBOARD,
    )
    return ConversationHandler.END


def cancel_booking_callback(update: Update, context: CallbackContext) -> int:
    query = update.callback_query
    query.answer()

    context.user_data.pop("booking", None)
    query.edit_message_caption(
        caption=f"{query.message.caption}\n\nHolat: Bron bekor qilindi."
    )
    query.message.reply_text(
        "Asosiy menyu:",
        reply_markup=BOOKING_MENU_KEYBOARD,
    )
    return ConversationHandler.END