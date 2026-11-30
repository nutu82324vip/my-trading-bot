import asyncio
import logging
import os
import random
import re
from datetime import datetime, timezone, timedelta

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import FSInputFile

# ================= НАСТРОЙКИ ИЗ ОКРУЖЕНИЯ RENDER =================
USER_BOT_TOKEN = os.getenv("USER_BOT_TOKEN", "ТОКЕН_ОСНОВНОГО_БОТА")
ADMIN_BOT_TOKEN = os.getenv("ADMIN_BOT_TOKEN", "ТОКЕН_АДМИН_БОТА")
ADMIN_ID = int(os.getenv("ADMIN_ID", 123456789))
SECRET_CODE = os.getenv("SECRET_CODE", "MASTER_TRADING_777_")
LINK = "https://u3.shortink.io/cabinet/demo-quick-high-low?utm_campaign=850173&utm_source=affiliate&utm_medium=sr&a=RLQDltKf13Zlrj&al=1771346&ac=smart-link&cid=960963&code=WELCOME50"

logging.basicConfig(level=logging.INFO)

# Инициализация двух ботов
user_bot = Bot(token=USER_BOT_TOKEN)
admin_bot = Bot(token=ADMIN_BOT_TOKEN)

user_dp = Dispatcher()
admin_dp = Dispatcher()

# ================= АКТИВЫ (ПОЛНЫЙ СПИСОК) =================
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
        "🇨🇦🇯🇵 CAD/JPY", "🇨🇭🇯🇵 CHF/JPY", "🇳🇿🇯🇵 NZD/JPY"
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

EXPIRATIONS = ["1 минута", "3 минуты", "5 минут"]
INTERVALS = [
    "S5 (5 сек)", "S10 (10 сек)", "S15 (15 сек)", "S30 (30 сек)", 
    "M1 (1 мин)", "M2 (2 мин)", "M3 (3 мин)", "M4 (4 мин)", "M5 (5 мин)", 
    "M6 (6 мин)", "M7 (7 мин)", "M8 (8 мин)", "M9 (9 мин)", "M10 (10 мин)", 
    "M12 (12 мин)", "M15 (15 мин)", "M30 (30 мин)", "H1", "H4", "D1"
]

# ================= ТЕКСТА =================
TEXTS = {
    "ru": {
        "choose_lang": "Выберите язык / Select language / Оберіть мову",
        "reg_text": "Привет! 👋\n\nДля начала работы зарегистрируйся по нашей ссылке:\n👇 Нажми на кнопку ниже\n\nПосле регистрации нажми 'Готово'.",
        "btn_reg": "🔗 Регистрация",
        "btn_done": "✅ Готово",
        "ask_id": "Отправь свой ID (только 8 цифр):",
        "invalid_id": "❌ Ошибка! ID должен состоять ровно из 8 цифр. Попробуй еще раз:",
        "wait_admin": "⏳ Запрос отправлен! Ждите подтверждения от владельца.",
        "approved": "🎉 Владелец одобрил вашу заявку!\n\nПоследний шаг: пополните баланс от 10$ и введите промокод WELCOME50.\n\nПосле пополнения нажмите 'Готово'.",
        "success_text": "👑 ЧТО ТЕБЯ ЖДЁТ В MASTER TRADE?\n\nПосле вступления в команду тебе открывается доступ ко всему необходимому для обучения и развития:\n\n🔥 VIP-канал — сигналы, аналитика и полезная информация.\n\n🎓 Академия — обучение трейдингу, стратегии и разборы сделок.\n\n🤝 Командный чат — общение, поддержка и обмен опытом с участниками.\n\n🤖 MT-бот — удобный доступ к инструментам и материалам команды.\n\n📈 Обучение и практика — развитие навыков, понимание рынка и работа над результатами.\n\nMASTER TRADE — развивайся, учись и двигайся к своим целям вместе с командой! 👑",
        "btn_go_signals": "🚀 Перейти к сигналам",
        "main_menu": "Выберите действие:",
        "btn_manual": "📊 Выбрать актив",
        "btn_auto": "🤖 Автоматический поиск",
        "choose_cat": "Выберите категорию:",
        "choose_asset": "Выберите актив:",
        "choose_exp": "Выберите экспирацию:",
        "choose_int": "Выберите интервал:",
        "loading": "🔍 Анализируем рынок...\n",
        "signal": "⚡ НОВЫЙ ТОРГОВЫЙ СИГНАЛ\n\n💱 Актив: {asset}\n{direction_emoji} Направление: {direction}\n🕒 Время входа: {time} UTC\n⏳ Экспирация: {exp}\n⏱ Интервал: {int}\n\n👑 MASTER SIGNAL\nУдачной торговли!",
        "back": "🔙 Назад",
        "rejected": "❌ Владелец отклонил вашу заявку."
    },
    "en": {
        "choose_lang": "Select language",
        "reg_text": "Hello! 👋\n\nTo start, register using our link:\n👇 Click the button below\n\nAfter registration, click 'Done'.",
        "btn_reg": "🔗 Registration",
        "btn_done": "✅ Done",
        "ask_id": "Send your ID (exactly 8 digits):",
        "invalid_id": "❌ Error! ID must be exactly 8 digits. Try again:",
        "wait_admin": "⏳ Request sent! Wait for admin approval.",
        "approved": "🎉 Admin approved your request!\n\nLast step: deposit $10+ and use promo code WELCOME50.\n\nClick 'Done' after depositing.",
        "success_text": "👑 WHAT AWAITS YOU IN MASTER TRADE?\n\nAfter joining the team, you get access to everything you need for learning and development:\n\n🔥 VIP channel — signals, analytics, and useful information.\n\n🎓 Academy — trading education, strategies, and trade breakdowns.\n\n🤝 Team chat — communication, support, and experience exchange with members.\n\n🤖 MT-bot — convenient access to team tools and materials.\n\n📈 Education and practice — skill development, market understanding, and working on results.\n\nMASTER TRADE — develop, learn, and move towards your goals with the team! 👑",
        "btn_go_signals": "🚀 Go to signals",
        "main_menu": "Choose an action:",
        "btn_manual": "📊 Choose asset",
        "btn_auto": "🤖 Auto-search",
        "choose_cat": "Choose category:",
        "choose_asset": "Choose asset:",
        "choose_exp": "Choose expiration:",
        "choose_int": "Choose interval:",
        "loading": "🔍 Analyzing market...\n",
        "signal": "⚡ NEW TRADING SIGNAL\n\n💱 Asset: {asset}\n{direction_emoji} Direction: {direction}\n🕒 Entry time: {time} UTC\n⏳ Expiration: {exp}\n⏱ Interval: {int}\n\n👑 MASTER SIGNAL\nGood luck!",
        "back": "🔙 Back",
        "rejected": "❌ Admin rejected your request."
    },
    "ua": {
        "choose_lang": "Оберіть мову",
        "reg_text": "Привіт! 👋\n\nДля початку роботи зареєструйся за нашим посиланням:\n👇 Натисни на кнопку нижче\n\nПісля реєстрації натисни 'Готово'.",
        "btn_reg": "🔗 Реєстрація",
        "btn_done": "✅ Готово",
        "ask_id": "Відправ свій ID (тільки 8 цифр):",
        "invalid_id": "❌ Помилка! ID повинен складатися рівно з 8 цифр. Спробуй ще раз:",
        "wait_admin": "⏳ Запит надіслано! Чекайте на підтвердження від власника.",
        "approved": "🎉 Власник схвалив вашу заявку!\n\nОстанній крок: поповніть баланс від 10$ та введіть промокод WELCOME50.\n\nПісля поповнення натисніть 'Готово'.",
        "success_text": "👑 ЩО НА ТЕБЕ ЧЕКАЄ В MASTER TRADE?\n\nПісля вступу до команди тобі відкривається доступ до всього необхідного для навчання та розвитку:\n\n🔥 VIP-канал — сигнали, аналітика та корисна інформація.\n\n🎓 Академія — навчання трейдингу, стратегії та розбори угод.\n\n🤝 Командний чат — спілкування, підтримка та обмін досвідом з учасниками.\n\n🤖 MT-бот — зручний доступ до інструментів та матеріалів команди.\n\n📈 Навчання та практика — розвиток навичок, розуміння ринку та робота над результатами.\n\nMASTER TRADE — розвивайся, навчайся та рухайся до своїх цілей разом з командою! 👑",
        "btn_go_signals": "🚀 Перейти до сигналів",
        "main_menu": "Оберіть дію:",
        "btn_manual": "📊 Обрати актив",
        "btn_auto": "🤖 Автоматичний пошук",
        "choose_cat": "Оберіть категорію:",
        "choose_asset": "Оберіть актив:",
        "choose_exp": "Оберіть експірацію:",
        "choose_int": "Оберіть інтервал:",
        "loading": "🔍 Аналізуємо ринок...\n",
        "signal": "⚡ НОВИЙ ТОРГОВИЙ СИГНАЛ\n\n💱 Актив: {asset}\n{direction_emoji} Напрямок: {direction}\n🕒 Час входу: {time} UTC\n⏳ Експірація: {exp}\n⏱ Інтервал: {int}\n\n👑 MASTER SIGNAL\nУдачі в торгівлі!",
        "back": "🔙 Назад",
        "rejected": "❌ Власник відхилив вашу заявку."
    }
}

class RegStates(StatesGroup):
    lang = State()
    reg_link = State()
    wait_id = State()
    wait_admin = State()
    wait_deposit = State()

class SignalStates(StatesGroup):
    main_menu = State()
    category = State()
    asset = State()
    expiration = State()
    interval = State()
    loading = State()

def get_text(lang, key, **kwargs):
    return TEXTS.get(lang, TEXTS["ru"]).get(key, "").format(**kwargs)

def get_lang_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="🇷🇺 Русский", callback_data="lang_ru")
    builder.button(text="🇬🇧 English", callback_data="lang_en")
    builder.button(text="🇺🇦 Українська", callback_data="lang_ua")
    builder.adjust(1)
    return builder.as_markup()

def get_reg_kb(lang):
    builder = InlineKeyboardBuilder()
    builder.button(text=get_text(lang, "btn_reg"), url=LINK)
    builder.button(text=get_text(lang, "btn_done"), callback_data="reg_done")
    builder.adjust(1)
    return builder.as_markup()

def get_main_menu_kb(lang):
    builder = InlineKeyboardBuilder()
    builder.button(text=get_text(lang, "btn_manual"), callback_data="menu_manual")
    builder.button(text=get_text(lang, "btn_auto"), callback_data="menu_auto")
    builder.adjust(1)
    return builder.as_markup()

def get_go_signals_kb(lang):
    builder = InlineKeyboardBuilder()
    builder.button(text=get_text(lang, "btn_go_signals"), callback_data="menu_manual")
    builder.adjust(1)
    return builder.as_markup()

def get_categories_kb(lang):
    builder = InlineKeyboardBuilder()
    builder.button(text="💱 Валюта", callback_data="cat_currency")
    builder.button(text="🪙 Криптовалюта", callback_data="cat_crypto")
    builder.button(text="🥇 Сырье", callback_data="cat_commodity")
    builder.button(text="📈 Акции", callback_data="cat_stock")
    builder.button(text="📉 Индексы", callback_data="cat_index")
    builder.button(text=get_text(lang, "back"), callback_data="menu_back")
    builder.adjust(2, 2, 1, 1)
    return builder.as_markup()

def get_assets_kb(lang, cat):
    builder = InlineKeyboardBuilder()
    for i, asset in enumerate(ASSETS.get(cat, [])):
        builder.button(text=asset, callback_data=f"asset_{cat}_{i}")
    builder.button(text=get_text(lang, "back"), callback_data="back_to_cat")
    builder.adjust(2)
    return builder.as_markup()

def get_expiration_kb(lang):
    builder = InlineKeyboardBuilder()
    for exp in EXPIRATIONS:
        builder.button(text=exp, callback_data=f"exp_{exp}")
    builder.adjust(2)
    return builder.as_markup()

def get_interval_kb(lang):
    builder = InlineKeyboardBuilder()
    for intv in INTERVALS:
        builder.button(text=intv, callback_data=f"int_{intv}")
    builder.adjust(3)
    return builder.as_markup()

# ================= ФУНКЦИЯ УСПЕХА =================
async def send_success_screen(chat_id, lang):
    text = get_text(lang, "success_text")
    kb = get_go_signals_kb(lang)
    try:
        photo = FSInputFile("success.png")
        await user_bot.send_photo(chat_id, photo=photo, caption=text, reply_markup=kb)
    except Exception as e:
        logging.error(f"Ошибка отправки success.png: {e}")
        await user_bot.send_message(chat_id, text, reply_markup=kb)

# ================= ХЕНДЛЕРЫ ОСНОВНОГО БОТА =================

@user_dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Выберите язык / Select language / Оберіть мову:", reply_markup=get_lang_kb())
    await state.set_state(RegStates.lang)

@user_dp.message(F.text == SECRET_CODE)
async def bypass_registration(message: types.Message, state: FSMContext):
    await state.update_data(lang="ru") 
    await send_success_screen(message.chat.id, "ru")
    await state.set_state(SignalStates.main_menu)

@user_dp.callback_query(RegStates.lang, F.data.startswith("lang_"))
async def set_lang(callback: types.CallbackQuery, state: FSMContext):
    lang = callback.data.split("_")[1]
    await state.update_data(lang=lang)
    await callback.message.edit_text(
        get_text(lang, "reg_text"), 
        reply_markup=get_reg_kb(lang), 
        disable_web_page_preview=True
    )
    await state.set_state(RegStates.reg_link)
    await callback.answer()

@user_dp.callback_query(RegStates.reg_link, F.data == "reg_done")
async def reg_done(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    await callback.message.edit_text(get_text(lang, "ask_id"))
    await state.set_state(RegStates.wait_id)
    await callback.answer()

@user_dp.message(RegStates.wait_id)
async def process_id(message: types.Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    text = message.text.strip()
    
    if not re.fullmatch(r"\d{8}", text):
        await message.answer(get_text(lang, "invalid_id"))
        return
    
    await message.answer(get_text(lang, "wait_admin"))
    
    admin_kb = InlineKeyboardBuilder()
    admin_kb.button(text="✅ Одобрить", callback_data=f"adm_ok_{message.from_user.id}_{lang}")
    admin_kb.button(text="❌ Отклонить", callback_data=f"adm_no_{message.from_user.id}_{lang}")
    
    await admin_bot.send_message(
        ADMIN_ID, 
        f"🔔 Новый запрос!\n👤 Юзер: @{message.from_user.username} (ID: {message.from_user.id})\n🆔 Отправил ID: `{text}`\n🌐 Язык: {lang.upper()}",
        reply_markup=admin_kb.as_markup(),
        parse_mode="Markdown"
    )
    await state.set_state(RegStates.wait_admin)

@user_dp.callback_query(F.data == "dep_done")
async def deposit_done(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    await send_success_screen(callback.message.chat.id, lang)
    await state.set_state(SignalStates.main_menu)
    await callback.answer()

@user_dp.callback_query(SignalStates.main_menu, F.data == "menu_manual")
async def manual_signal(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    await callback.message.edit_text(get_text(lang, "choose_cat"), reply_markup=get_categories_kb(lang))
    await state.set_state(SignalStates.category)
    await callback.answer()

@user_dp.callback_query(SignalStates.category, F.data.startswith("cat_"))
async def choose_category(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    cat = callback.data.split("_")[1]
    await state.update_data(cat=cat)
    await callback.message.edit_text(get_text(lang, "choose_asset"), reply_markup=get_assets_kb(lang, cat))
    await state.set_state(SignalStates.asset)
    await callback.answer()

@user_dp.callback_query(SignalStates.category, F.data == "menu_back")
async def back_to_menu(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    await callback.message.edit_text(get_text(lang, "main_menu"), reply_markup=get_main_menu_kb(lang))
    await state.set_state(SignalStates.main_menu)
    await callback.answer()

@user_dp.callback_query(SignalStates.asset, F.data.startswith("asset_"))
async def choose_asset(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    parts = callback.data.split("_")
    cat = parts[1]
    idx = int(parts[2])
    asset = ASSETS[cat][idx]
    await state.update_data(asset=asset)
    await callback.message.edit_text(get_text(lang, "choose_exp"), reply_markup=get_expiration_kb(lang))
    await state.set_state(SignalStates.expiration)
    await callback.answer()

@user_dp.callback_query(SignalStates.asset, F.data == "back_to_cat")
async def back_to_cat(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    await callback.message.edit_text(get_text(lang, "choose_cat"), reply_markup=get_categories_kb(lang))
    await state.set_state(SignalStates.category)
    await callback.answer()

@user_dp.callback_query(SignalStates.expiration, F.data.startswith("exp_"))
async def choose_expiration(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    exp = callback.data.split("_", 1)[1]
    await state.update_data(exp=exp)
    await callback.message.edit_text(get_text(lang, "choose_int"), reply_markup=get_interval_kb(lang))
    await state.set_state(SignalStates.interval)
    await callback.answer()

@user_dp.callback_query(SignalStates.interval, F.data.startswith("int_"))
async def choose_interval(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    intv = callback.data.split("_", 1)[1]
    await state.update_data(intv=intv)
    await state.set_state(SignalStates.loading)
    await callback.answer()
    
    for i in range(10, 110, 10):
        await asyncio.sleep(0.3)
        text = get_text(lang, "loading") + f"`{i}%` " + ("🟩" * (i//10)) + ("⬜" * (10 - i//10))
        try:
            await callback.message.edit_text(text, parse_mode="Markdown")
        except:
            pass 
    
    await send_signal(callback.message, state, manual=True)

@user_dp.callback_query(SignalStates.main_menu, F.data == "menu_auto")
async def auto_signal(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    await state.set_state(SignalStates.loading)
    await callback.answer()
    
    for i in range(10, 110, 10):
        await asyncio.sleep(0.3)
        text = get_text(lang, "loading") + f"`{i}%` " + ("🟩" * (i//10)) + ("⬜" * (10 - i//10))
        try:
            await callback.message.edit_text(text, parse_mode="Markdown")
        except:
            pass
    
    await send_signal(callback.message, state, manual=False)

async def send_signal(message: types.Message, state: FSMContext, manual: bool):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    
    if manual:
        asset = data.get("asset")
        exp = data.get("exp")
        intv = data.get("intv")
    else:
        all_assets = [a for sublist in ASSETS.values() for a in sublist]
        asset = random.choice(all_assets)
        exp = random.choice(EXPIRATIONS)
        intv = random.choice(INTERVALS)
        
    direction = random.choice(["ВВЕРХ", "ВНИЗ"])
    direction_emoji = "🟢" if direction == "ВВЕРХ" else "🔴"
    
    now = datetime.now(timezone.utc)
    entry_time = (now + timedelta(minutes=5)).strftime("%H:%M")
    
    signal_text = get_text(lang, "signal", 
        asset=asset, 
        direction_emoji=direction_emoji, 
        direction=direction, 
        time=entry_time, 
        exp=exp, 
        int=intv
    )
    
    img_path = "bull.png" if direction == "ВВЕРХ" else "bear.png"
    try:
        photo = FSInputFile(img_path)
        await message.answer_photo(photo=photo, caption=signal_text)
        try:
            await message.delete()
        except:
            pass
    except Exception:
        await message.edit_text(signal_text)
    
    await asyncio.sleep(1)
    await message.answer(get_text(lang, "main_menu"), reply_markup=get_main_menu_kb(lang))
    await state.set_state(SignalStates.main_menu)

# ================= ХЕНДЛЕРЫ АДМИН-БОТА =================

@admin_dp.callback_query(F.data.startswith("adm_ok_"))
async def admin_approve(callback: types.CallbackQuery):
    _, _, user_id, lang = callback.data.split("_")
    user_id = int(user_id)
    
    dep_kb = InlineKeyboardBuilder()
    dep_kb.button(text=get_text(lang, "btn_done"), callback_data="dep_done")
    
    try:
        await user_bot.send_message(user_id, get_text(lang, "approved"), reply_markup=dep_kb.as_markup())
        await callback.message.edit_text(f"✅ Юзер {user_id} одобрен.")
    except Exception as e:
        await callback.message.answer(f"Ошибка отправки юзеру: {e}")
    await callback.answer()

@admin_dp.callback_query(F.data.startswith("adm_no_"))
async def admin_reject(callback: types.CallbackQuery):
    _, _, user_id, lang = callback.data.split("_")
    user_id = int(user_id)
    try:
        await user_bot.send_message(user_id, get_text(lang, "rejected"))
        await callback.message.edit_text(f"❌ Юзер {user_id} отклонен.")
    except Exception as e:
        await callback.message.answer(f"Ошибка: {e}")
    await callback.answer()

# ================= ЗАПУСК =================
async def main():
    print("Бот Master Trade запущен! Оба бота работают.")
    await asyncio.gather(
        user_dp.start_polling(user_bot),
        admin_dp.start_polling(admin_bot)
    )

if __name__ == "__main__":
    asyncio.run(main())
