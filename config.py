import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    TOKEN = os.getenv("TOKEN")


ROOM_PRICES = {
    "Standart": 350_000,
    "Lyuks": 600_000,
    "Oilaviy": 800_000,
}


class RegisterStates:
    FULL_NAME, PHOTO, PHONE = range(3)


class BookingStates:
    ROOM_TYPE, CHECK_IN, NIGHTS, CONFIRM = range(10, 14)


settings = Settings()