
import os
import sys
import asyncio
import secrets
import hashlib
from pathlib import Path
from datetime import timedelta

from dotenv import load_dotenv

# Django backend papkasini topish
BASE_DIR = Path(__file__).resolve().parent
BACKEND_DIR = BASE_DIR.parent / "backend"

sys.path.insert(0, str(BACKEND_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

from django.utils import timezone
from asgiref.sync import sync_to_async
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove
)


from market.models import PhoneVerification

env_path = BASE_DIR / ".env"

print("ENV manzili:", env_path)
print("ENV mavjudmi:", env_path.exists())

load_dotenv(env_path, override=True)

BOT_TOKEN = os.getenv("BOT_TOKEN")

print("TOKEN topildimi:", bool(BOT_TOKEN))

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN .env faylida topilmadi")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def normalize_phone(phone):
    d = "".join(c for c in phone if c.isdigit())
    return "998" + d if len(d) == 9 else d


@dp.message(CommandStart())
async def start(message: Message):
    parts = (message.text or "").split(maxsplit=1)

    if len(parts) != 2:
        await message.answer(
            "BarterUz tasdiqlash botiga xush kelibsiz.\n"
            "Kodni olish uchun saytdagi Telegram havolasi orqali kiring."
        )
        return

    token = parts[1].strip()

    try:
        from uuid import UUID
        UUID(token)
    except ValueError:
        await message.answer("Havola noto‘g‘ri. Saytdan qayta urinib ko‘ring.")
        return

    # Avval tokenni tekshirib, foydalanuvchiga bog‘laymiz
    if not await set_pending_user(token, message.from_user.id):
        await message.answer("Havola eskirgan. Saytdan yangi kod so‘rang.")
        return

    keyboard = ReplyKeyboardMarkup(
        keyboard=[[
            KeyboardButton(
                text="📱 Telefon raqamni yuborish",
                request_contact=True
            )
        ]],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await message.answer(
        "Telefon raqamingizni tasdiqlash uchun pastdagi tugmani bosing.",
        reply_markup=keyboard
    )


@sync_to_async
def set_pending_user(token, telegram_id):
    item = PhoneVerification.objects.filter(
        token=token,
        used=False,
        verified_at__isnull=True
    ).first()

    if not item or item.expires_at and item.expires_at < timezone.now():
        return False

    item.telegram_user_id = telegram_id
    item.save(update_fields=["telegram_user_id"])
    return True


@dp.message(F.contact)
async def receive_contact(message: Message):
    contact = message.contact

    if contact.user_id != message.from_user.id:
        await message.answer(
            "Iltimos, o‘zingizning telefon raqamingizni yuboring.",
            reply_markup=ReplyKeyboardRemove()
        )
        return

    result = await verify_and_create_code(
        message.from_user.id,
        contact.phone_number
    )

    if not result:
        await message.answer(
            "Tasdiqlash havolasi topilmadi yoki muddati tugagan. "
            "Saytdan qayta urinib ko‘ring.",
            reply_markup=ReplyKeyboardRemove()
        )
        return

    await message.answer(
        f"BarterUz tasdiqlash kodingiz: {result}\n\n"
        "Kod 5 daqiqa amal qiladi. Uni hech kimga bermang.",
        reply_markup=ReplyKeyboardRemove()
    )


@sync_to_async
def verify_and_create_code(telegram_id, phone):
    item = PhoneVerification.objects.filter(
        telegram_user_id=telegram_id,
        used=False,
        verified_at__isnull=True
    ).order_by("-created_at").first()

    if not item:
        return None

    if item.expires_at and item.expires_at < timezone.now():
        return None

    if normalize_phone(item.phone) != normalize_phone(phone):
        return None

    code = f"{secrets.randbelow(1000000):06d}"

    item.code_hash = hashlib.sha256(code.encode()).hexdigest()
    item.expires_at = timezone.now() + timedelta(minutes=5)
    item.verified_at = timezone.now()  # busiz ro‘yxatdan o‘tish ishlamaydi
    item.save(update_fields=["code_hash", "expires_at", "verified_at"])

    return code


async def main():
    print("BarterUz Telegram bot ishlayapti...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
