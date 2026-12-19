import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.client.default import DefaultBotProperties

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("Не задана переменная окружения BOT_TOKEN")

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👤 Моя информация", callback_data="my_info")],
            [InlineKeyboardButton(text="📨 Как узнать о другом", callback_data="how_forward")],
        ]
    )


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я покажу информацию об аккаунте.\n\n"
        "• Нажми «Моя информация» — покажу данные о тебе.\n"
        "• Перешли мне сообщение от нужного человека — покажу, что смогу.",
        reply_markup=main_menu(),
    )


@dp.callback_query(F.data == "my_info")
async def send_my_info(callback: CallbackQuery):
    user = callback.from_user
    await callback.message.answer(format_user(user, title="Информация о вашем аккаунте"))
    await callback.answer()


@dp.callback_query(F.data == "how_forward")
async def how_forward(callback: CallbackQuery):
    await callback.message.answer(
        "📨 <b>Как узнать информацию о другом человеке</b>\n\n"
        "1. Открой чат с нужным человеком.\n"
        "2. Перешли любое его сообщение этому боту.\n"
        "3. Я покажу доступные данные.\n\n"
        "⚠️ Telegram скрывает отправителя, если человек включил "
        "«Скрывать аккаунт при пересылке» — тогда я смогу показать только имя из оригинала."
    )
    await callback.answer()


@dp.message(F.forward_origin | F.forward_from)
async def handle_forward(message: Message):
    user = None
    title = "Информация о пересланном аккаунте"

    # Новый формат (Bot API 7.0+)
    origin = getattr(message, "forward_origin", None)
    if origin is not None:
        origin_type = getattr(origin, "type", None)
        if origin_type == "user":
            user = origin.sender_user
        elif origin_type == "hidden_user":
            await message.answer(
                "🔒 Отправитель скрыл аккаунт при пересылке.\n"
                f"Видно только имя: <b>{origin.sender_user_name}</b>"
            )
            return
        elif origin_type == "chat":
            chat = origin.sender_chat
            await message.answer(
                f"📢 Переслано из чата/канала:\n"
                f"Название: <b>{chat.title}</b>\n"
                f"ID: <code>{chat.id}</code>\n"
                f"Тип: {chat.type}\n"
                f"Username: @{chat.username if chat.username else 'нет'}"
            )
            return
        elif origin_type == "channel":
            chat = origin.chat
            await message.answer(
                f"📢 Переслано из канала:\n"
                f"Название: <b>{chat.title}</b>\n"
                f"ID: <code>{chat.id}</code>\n"
                f"Username: @{chat.username if chat.username else 'нет'}"
            )
            return

    # Старый формат (если ещё приходит)
    if user is None:
        user = getattr(message, "forward_from", None)

    if user is None:
        await message.answer("Не удалось определить отправителя пересланного сообщения.")
        return

    await message.answer(format_user(user, title=title))


def format_user(user, title: str = "Информация об аккаунте") -> str:
    return (
        f"👤 <b>{title}</b>\n\n"
        f"🆔 <b>ID:</b> <code>{user.id}</code>\n"
        f"📛 <b>Имя:</b> {user.first_name or 'не указано'}\n"
        f"📛 <b>Фамилия:</b> {user.last_name or 'не указана'}\n"
        f"🔗 <b>Username:</b> @{user.username if user.username else 'не указан'}\n"
        f"🌐 <b>Язык:</b> {user.language_code or 'не указан'}\n"
        f"🤖 <b>Бот:</b> {'да' if user.is_bot else 'нет'}\n"
        f"⭐ <b>Premium:</b> {'да' if getattr(user, 'is_premium', False) else 'нет'}\n"
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
