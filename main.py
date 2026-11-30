import asyncio
import logging
import os
import random
from datetime import datetime, timezone, timedelta

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import FSInputFile
from aiohttp import web

# ================= НАСТРОЙКИ =================
BOT_TOKEN = os.getenv("USER_BOT_TOKEN", "ТОКЕН_БОТА")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ================= АКТИВЫ =================
ASSETS = {
    "currency": [
        "🇪🇺🇺🇸 EUR/USD OTC", "🇦🇺🇺🇸 AUD/USD OTC", "🇪🇺🇬🇧 EUR/GBP OTC", "🇦🇺🇨🇭 AUD/CHF OTC",
        "🇦🇺🇳🇿 AUD/NZD OTC", "🇪🇺🇹🇷 EUR/TRY OTC", "🇬🇧🇦🇺 GBP/AUD OTC", "🇺🇸🇧🇷 USD/BRL OTC",
        "🇺🇸🇲🇽 USD/MXN OTC", "🇺🇸🇲🇾 USD/MYR OTC", "🇺🇸🇵🇭 USD/PHP OTC", "🇺🇸🇻🇳 USD/VND OTC",
        "🇿🇦🇺🇸 ZAR/USD OTC", "🇺🇦🇺🇸 UAH/USD OTC", "🇳🇬🇺🇸 NGN/USD OTC", "🇦🇪🇨🇳 AED/CNY OTC",
        "🇦🇺🇨🇦 AUD/CAD OTC", "🇧🇭🇨🇳 BHD/CNY OTC", "🇪🇺🇨🇭 EUR/CHF OTC", "🇴🇲🇨🇳 OMR/CNY OTC",
        "🇶🇦🇨🇳 QAR/CNY OTC", "🇹🇳🇺🇸 TND/USD OTC", "🇺🇸🇧🇩 USD/BDT OTC", "🇺🇸🇵🇰 USD/PKR OTC",
        "🇯🇴🇨🇳 JOD/CNY OTC", "🇺🇸🇦🇷 USD/ARS OTC", "🇨🇦🇯🇵 CAD/JPY OTC", "🇺🇸🇮🇳 USD/INR OTC",
        "🇺🇸🇮🇩 USD/IDR OTC", "🇾🇪🇺🇸 YER/USD OTC", "🇪🇺🇯🇵 EUR/JPY OTC", "🇺🇸🇩🇿 USD/DZD OTC",
        "🇺🇸🇨🇴 USD/COP OTC", "🇺🇸🇨🇱 USD/CLP OTC", "🇺🇸🇨🇦 USD/CAD OTC", "🇺🇸🇹🇭 USD/THB OTC",
        "🇲🇦🇺🇸 MAD/USD OTC", "🇺🇸🇯🇵 USD/JPY OTC", "🇬🇧🇯🇵 GBP/JPY OTC", "🇱🇧🇺🇸 LBP/USD OTC",
        "🇸🇦🇨🇳 SAR/CNY OTC", "🇰🇪🇺🇸 KES/USD OTC", "🇨🇭🇯🇵 CHF/JPY OTC", "🇨🇦🇨🇭 CAD/CHF OTC",
        "🇪🇺🇭🇺 EUR/HUF OTC", "🇨🇭🇳🇴 CHF/NOK OTC", "🇦🇺🇯🇵 AUD/JPY OTC", "🇺🇸🇸🇬 USD/SGD OTC",
        "🇺🇸🇪🇬 USD/EGP OTC", "🇺🇸🇨🇭 USD/CHF OTC", "🇺🇸🇨🇳 USD/CNH OTC", "🇳🇿🇺🇸 NZD/USD OTC",
        "🇳🇿🇯🇵 NZD/JPY OTC", "🇪🇺🇳🇿 EUR/NZD OTC", "🇬🇧🇺🇸 GBP/USD OTC", "🇬🇧🇨🇭 GBP/CHF OTC",
        "🇬🇧🇨🇦 GBP/CAD OTC", "🇦🇺🇨🇭 AUD/CHF", "🇦🇺🇺🇸 AUD/USD", "🇺🇸🇨🇦 USD/CAD",
        "🇺🇸🇯🇵 USD/JPY", "🇪🇺🇺🇸 EUR/USD", "🇬🇧🇺🇸 GBP/USD", "🇪🇺🇬🇧 EUR/GBP",
        "🇬🇧🇨🇭 GBP/CHF", "🇬🇧🇦🇺 GBP/AUD", "🇪🇺🇨🇭 EUR/CHF", "🇪🇺🇨🇦 EUR/CAD",
        "🇪🇺🇦🇺 EUR/AUD", "🇯🇵🇨🇦 CAD/JPY", "🇯🇵🇨🇭 CHF/JPY", "🇦🇺🇨🇦 AUD/CAD",
        "🇦🇺🇯🇵 AUD/JPY", "🇬🇧🇯🇵 GBP/JPY", "🇪🇺🇯🇵 EUR/JPY", "🇨🇦🇨🇭 CAD/CHF",
        "🇳🇿🇺🇸 NZD/USD", "🇺🇸🇨🇭 USD/CHF", "🇬🇧🇨🇦 GBP/CAD", "🇦🇺🇳🇿 AUD/NZD",
        "🇳🇿🇯🇵 NZD/JPY"
    ],
    "crypto": [
        "🪙 Bitcoin OTC", "🪙 Avalanche OTC", "🪙 Litecoin OTC", "🪙 Solana OTC", "🪙 Dogecoin OTC",
        "🪙 BNB OTC", "🪙 Polygon OTC", "🪙 Bitcoin ETF OTC", "🪙 Chainlink OTC", "🪙 Toncoin OTC",
        "🪙 Cardano OTC", "🪙 Ethereum OTC", "Ξ Ethereum", "🪙 Polkadot OTC", "🪙 Dash",
        "🪙 TRON OTC", "₿ Bitcoin", "🪙 BCH/EUR", "🪙 BCH/GBP", "🪙 BCH/JPY",
        "🪙 BTC/GBP", "🪙 BTC/JPY", "🪙 Solana", "🪙 Chainlink", "🪙 BNB",
        "🪙 Ripple", "🪙 Dogecoin", "🪙 Cardano", "🪙 TRON", "🪙 Avalanche",
        "🪙 Polkadot", "🪙 Litecoin", "🪙 Toncoin", "🪙 Shiba Inu", "🪙 NEAR",
        "🪙 Cosmos", "🪙 Uniswap", "🪙 Aptos", "🪙 Arbitrum", "🪙 Optimism",
        "🪙 Sui", "🪙 Injective", "🪙 Filecoin", "🪙 Ethereum Classic", "🪙 Bitcoin Cash",
        "🪙 Stellar", "🪙 Hedera", "🪙 Pepe"
    ],
    "commodity": [
        "🛢️ Brent Oil OTC", "🛢️ WTI Crude Oil OTC", "🥈 Silver OTC", "🥇 Gold OTC",
        "⛽ Natural Gas OTC", "⚪ Palladium spot OTC", "🔘 Platinum spot", "🥇 Gold"
    ],
    "stock": [
        "💻 Intel OTC", "🛒 Amazon OTC", "🎬 Netflix OTC", "🪟 Microsoft OTC", "🛒 Alibaba OTC",
        "⛽ ExxonMobil OTC", "🍔 McDonald's OTC", "💊 Pfizer Inc OTC", "🎮 GameStop Corp OTC",
        "💳 American Express OTC", "🚗 Tesla OTC", "💳 VISA OTC", "⛏️ Marathon Digital Holdings OTC",
        "🍎 Apple OTC", "🏦 Citigroup Inc OTC", "🪙 Coinbase Global OTC", "📘 FACEBOOK INC OTC",
        "⚡ Advanced Micro Devices OTC", "💊 Johnson & Johnson OTC", "📦 FedEx OTC", "✈️ Boeing Company OTC",
        "🤖 Palantir Technologies OTC", "🌐 Cisco OTC"
    ],
    "index": [
        "📊 US100 OTC", "📈 SP500", "📊 SP500 OTC", "🇦🇺 AUS 200", "📉 VIX OTC"
    ]
}

# Много вариантов экспирации
EXPIRATIONS = [
    "5 секунд", "15 секунд", "30 секунд",
    "1 минута", "2 минуты", "3 минуты", "5 минут",
    "10 минут", "15 минут", "30 минут",
    "1 час", "4 часа",
]

INTERVALS = [
    "S5 (5 сек)", "S10 (10 сек)", "S15 (15 сек)", "S30 (30 сек)",
    "M1 (1 мин)", "M2 (2 мин)", "M3 (3 мин)", "M4 (4 мин)", "M5 (5 мин)",
    "M6 (6 мин)", "M7 (7 мин)", "M8 (8 мин)", "M9 (9 мин)", "M10 (10 мин)",
    "M12 (12 мин)", "M15 (15 мин)", "M30 (30 мин)", "H1", "H4", "D1"
]

CATEGORY_NAMES = {
    "currency": "💱 Валюта",
    "crypto": "🪙 Криптовалюта",
    "commodity": "🥇 Сырье",
    "stock": "📈 Акции",
    "index": "📉 Индексы",
}

# ================= ТЕКСТЫ =================
WELCOME_TEXT = (
    "👋 Привет, {name}!\n\n"
    "Добро пожаловать в MASTER TRADE 👑\n\n"
    "Ты попал в пространство трейдинга, где тебя ждут торговые сигналы, обучение и поддержка команды.\n\n"
    "📊 Здесь ты найдёшь:\n"
    "— Сигналы для торговли\n"
    "— VIP-канал с аналитикой\n"
    "— Академию трейдинга\n"
    "— Чат с участниками команды\n"
    "— Обучение и разборы сделок\n\n"
    "👑 ЧТО ТЕБЯ ЖДЁТ В MASTER TRADE?\n\n"
    "🔥 VIP-канал — сигналы, аналитика и полезная информация.\n"
    "🎓 Академия — обучение трейдингу, стратегии и разборы сделок.\n"
    "🤝 Командный чат — общение, поддержка и обмен опытом.\n"
    "🤖 MT-бот — удобный доступ к инструментам и материалам команды.\n"
    "📈 Обучение и практика — развитие навыков и понимание рынка.\n\n"
    "MASTER TRADE — развивайся, учись и двигайся к своим целям вместе с командой! 👑"
)

DISCLAIMER = (
    "ℹ️ Демонстрационный сигнал, сгенерирован случайно. "
    "Не является финансовой рекомендацией. Торговля несёт риск потери капитала."
)

SIGNAL_TEXT = (
    "⚡ НОВЫЙ СИГНАЛ\n\n"
    "💱 Актив: {asset}\n"
    "{emoji} Направление: {direction}\n"
    "🕒 Время входа: {time} UTC\n"
    "⏳ Экспирация: {exp}\n"
    "⏱ Интервал: {intv}\n\n"
    "👑 MASTER TRADE\n\n"
    + DISCLAIMER
)


class SignalStates(StatesGroup):
    lang = State()
    main_menu = State()
    category = State()
    asset = State()
    expiration = State()
    interval = State()
    loading = State()


# ================= КЛАВИАТУРЫ =================
def lang_kb():
    b = InlineKeyboardBuilder()
    b.button(text="🇷🇺 Русский", callback_data="lang_ru")
    b.button(text="🇬🇧 English", callback_data="lang_en")
    b.button(text="🇺🇦 Українська", callback_data="lang_ua")
    b.adjust(1)
    return b.as_markup()


def go_signals_kb():
    b = InlineKeyboardBuilder()
    b.button(text="🚀 Перейти к сигналам", callback_data="menu_main")
    return b.as_markup()


def main_menu_kb():
    b = InlineKeyboardBuilder()
    b.button(text="📊 Выбрать актив", callback_data="menu_manual")
    b.button(text="🎲 Случайный сигнал", callback_data="menu_auto")
    b.adjust(1)
    return b.as_markup()


def categories_kb():
    b = InlineKeyboardBuilder()
    for key, name in CATEGORY_NAMES.items():
        b.button(text=name, callback_data=f"cat_{key}")
    b.button(text="🔙 Назад", callback_data="menu_back")
    b.adjust(2, 2, 1, 1)
    return b.as_markup()


def assets_kb(cat):
    b = InlineKeyboardBuilder()
    for i, asset in enumerate(ASSETS[cat]):
        b.button(text=asset, callback_data=f"asset_{cat}_{i}")
    b.button(text="🔙 Назад", callback_data="back_to_cat")
    b.adjust(2)
    return b.as_markup()


def expiration_kb():
    b = InlineKeyboardBuilder()
    for i, exp in enumerate(EXPIRATIONS):
        b.button(text=exp, callback_data=f"exp_{i}")
    b.button(text="🔙 Назад", callback_data="back_to_asset")
    b.adjust(3)
    return b.as_markup()


def interval_kb():
    b = InlineKeyboardBuilder()
    for i, intv in enumerate(INTERVALS):
        b.button(text=intv, callback_data=f"int_{i}")
    b.adjust(3)
    return b.as_markup()


# ================= ВСПОМОГАТЕЛЬНОЕ =================
async def safe_delete(message: types.Message):
    try:
        await message.delete()
    except Exception:
        pass


async def show_progress(msg: types.Message):
    for i in range(10, 110, 10):
        await asyncio.sleep(0.4)
        bar = "🟩" * (i // 10) + "⬜" * (10 - i // 10)
        try:
            await msg.edit_text(f"⏳ Формируем сигнал...\n\n{bar}  {i}%")
        except Exception:
            pass


async def send_signal(chat_id: int, state: FSMContext, progress_msg: types.Message, manual: bool):
    data = await state.get_data()

    if manual:
        asset = data["asset"]
        exp = data["exp"]
        intv = data["intv"]
    else:
        asset = random.choice([a for lst in ASSETS.values() for a in lst])
        exp = random.choice(EXPIRATIONS)
        intv = random.choice(INTERVALS)

    direction = random.choice(["ВВЕРХ", "ВНИЗ"])
    emoji = "🟢" if direction == "ВВЕРХ" else "🔴"

    # Реальное текущее время (UTC) + 1 минута
    entry_time = (datetime.now(timezone.utc) + timedelta(minutes=1)).strftime("%H:%M")

    caption = SIGNAL_TEXT.format(
        asset=asset, emoji=emoji, direction=direction,
        time=entry_time, exp=exp, intv=intv,
    )

    img = "bull.png" if direction == "ВВЕРХ" else "bear.png"

    await safe_delete(progress_msg)
    try:
        await bot.send_photo(chat_id, FSInputFile(img), caption=caption)
    except Exception as e:
        logging.error(f"Не удалось отправить картинку {img}: {e}")
        await bot.send_message(chat_id, caption)

    await asyncio.sleep(1)
    await bot.send_message(chat_id, "Выберите действие:", reply_markup=main_menu_kb())
    await state.set_state(SignalStates.main_menu)


# ================= ХЕНДЛЕРЫ =================
@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Выберите язык / Select language / Оберіть мову",
        reply_markup=lang_kb(),
    )
    await state.set_state(SignalStates.lang)


@dp.callback_query(SignalStates.lang, F.data.startswith("lang_"))
async def set_lang(callback: types.CallbackQuery, state: FSMContext):
    await state.update_data(lang=callback.data.split("_")[1])
    await callback.answer()
    await safe_delete(callback.message)  # убираем выбор языка

    name = callback.from_user.first_name
    text = WELCOME_TEXT.format(name=name)
    chat_id = callback.message.chat.id

    # Это сообщение НЕ удаляется
    try:
        await bot.send_photo(
            chat_id, FSInputFile("success.png"),
            caption=text, reply_markup=go_signals_kb(),
        )
    except Exception as e:
        logging.error(f"success.png: {e}")
        await bot.send_message(chat_id, text, reply_markup=go_signals_kb())
    await state.set_state(SignalStates.main_menu)


@dp.callback_query(SignalStates.main_menu, F.data == "menu_main")
async def open_menu(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    # Приветственное сообщение остаётся, убираем только кнопку
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await callback.message.answer("Выберите действие:", reply_markup=main_menu_kb())


@dp.callback_query(SignalStates.main_menu, F.data == "menu_manual")
async def manual_signal(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await safe_delete(callback.message)
    await callback.message.answer("Выберите категорию:", reply_markup=categories_kb())
    await state.set_state(SignalStates.category)


@dp.callback_query(SignalStates.category, F.data == "menu_back")
async def back_to_menu(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await safe_delete(callback.message)
    await callback.message.answer("Выберите действие:", reply_markup=main_menu_kb())
    await state.set_state(SignalStates.main_menu)


@dp.callback_query(SignalStates.category, F.data.startswith("cat_"))
async def choose_category(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    cat = callback.data.split("_", 1)[1]
    await state.update_data(cat=cat)
    await safe_delete(callback.message)
    await callback.message.answer(
        f"{CATEGORY_NAMES[cat]}\n\nВыберите актив:", reply_markup=assets_kb(cat)
    )
    await state.set_state(SignalStates.asset)


@dp.callback_query(SignalStates.asset, F.data == "back_to_cat")
async def back_to_cat(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await safe_delete(callback.message)
    await callback.message.answer("Выберите категорию:", reply_markup=categories_kb())
    await state.set_state(SignalStates.category)


@dp.callback_query(SignalStates.asset, F.data.startswith("asset_"))
async def choose_asset(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    _, cat, idx = callback.data.split("_")
    asset = ASSETS[cat][int(idx)]
    await state.update_data(asset=asset)
    await safe_delete(callback.message)
    await callback.message.answer(
        f"💱 {asset}\n\nВыберите экспирацию:", reply_markup=expiration_kb()
    )
    await state.set_state(SignalStates.expiration)


@dp.callback_query(SignalStates.expiration, F.data == "back_to_asset")
async def back_to_asset(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    data = await state.get_data()
    cat = data.get("cat", "currency")
    await safe_delete(callback.message)
    await callback.message.answer(
        f"{CATEGORY_NAMES[cat]}\n\nВыберите актив:", reply_markup=assets_kb(cat)
    )
    await state.set_state(SignalStates.asset)


@dp.callback_query(SignalStates.expiration, F.data.startswith("exp_"))
async def choose_expiration(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    exp = EXPIRATIONS[int(callback.data.split("_")[1])]
    await state.update_data(exp=exp)
    await safe_delete(callback.message)
    await callback.message.answer(
        f"⏳ Экспирация: {exp}\n\nВыберите интервал:", reply_markup=interval_kb()
    )
    await state.set_state(SignalStates.interval)


@dp.callback_query(SignalStates.interval, F.data.startswith("int_"))
async def choose_interval(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    intv = INTERVALS[int(callback.data.split("_")[1])]
    await state.update_data(intv=intv)
    await state.set_state(SignalStates.loading)
    chat_id = callback.message.chat.id
    await safe_delete(callback.message)

    msg = await bot.send_message(chat_id, "⏳ Формируем сигнал...")
    await show_progress(msg)
    await send_signal(chat_id, state, msg, manual=True)


@dp.callback_query(SignalStates.main_menu, F.data == "menu_auto")
async def auto_signal(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(SignalStates.loading)
    chat_id = callback.message.chat.id
    await safe_delete(callback.message)

    msg = await bot.send_message(chat_id, "⏳ Формируем сигнал...")
    await show_progress(msg)
    await send_signal(chat_id, state, msg, manual=False)


# ================= МИНИ-СЕРВЕР (для Render) =================
async def handle(request):
    return web.Response(text="Bot is running!")


async def start_dummy_server():
    port = int(os.environ.get("PORT", 8080))
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", port).start()
    print(f"Мини-сервер запущен на порту {port}")


async def main():
    print("Бот Master Trade запущен!")
    await start_dummy_server()
    await dp.start_polling(bot, drop_pending_updates=True)


if __name__ == "__main__":
    asyncio.run(main())
