import os
import logging
from telegram import (
    InlineKeyboardButton, InlineKeyboardMarkup, Update,
    KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove,
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ContextTypes, filters,
)

TOKEN = "9224925057:AAEwHWkSs_F5tv_9esMycfUDPrtUPd34aqw"
OWNER_ID = int(os.environ.get("OWNER_ID", "684049232"))

PAYMENT_INFO = (
    "📱 Telebirr / ቴሌብር: 0911988885 (Yeabisra Beyene)\n"
    "🏦 Commercial Bank of Ethiopia / ንግድ ባንክ: 1000286383746 (Yeabisra Beyene)"
)

LINE = "━━━━━━━━━━━━━━"

# New: the delivery people you can choose from
DELIVERY = {
    "hope": ("🛵 ሆፕ ዴሊቨሪ / Hope Delivery", "0926069005"),
    "eyasu": ("🛵 እያሱ ዴሊቨሪ / Eyasu Delivery", "0916990099"),
}


def welcome_text(name=""):
    hello = f"👋 {name}\n" if name else ""
    return (
        f"{hello}🍦🥤 እንኳን ወደ ኖቫ ሼክ ጁስ እና አይስክሬም በደህና መጡ!\n"
        "Welcome to Novashake Juice and Ice Cream!\n\n"
        "👇 ሜኑ ይምረጡ / Choose from the menu:"
    )


MENU = {
    "shake": {
        "title": "🥤 ሼክ / Shakes",
        "items": {
            "choco_m": ("🍫 ቸኮሌት ሼክ / Chocolate Shake (Medium)", 200),
            "choco_l": ("🍫 ቸኮሌት ሼክ / Chocolate Shake (Large)", 250),
            "protein_m": ("💪 ፕሮቲን ሼክ / Protein Shake (Medium)", 200),
            "protein_l": ("💪 ፕሮቲን ሼክ / Protein Shake (Large)", 250),
            "straw_m": ("🍓 እንጆሪ ሼክ / Strawberry Shake (Medium)", 250),
            "straw_l": ("🍓 እንጆሪ ሼክ / Strawberry Shake (Large)", 300),
            "milk_m": ("🥛 ሚልክ ሼክ / Milkshake (Medium)", 200),
            "milk_l": ("🥛 ሚልክ ሼክ / Milkshake (Large)", 250),
            "magnum_m": ("🍨 ማግኑም / Magnum (Medium)", 200),
            "magnum_l": ("🍨 ማግኑም / Magnum (Large)", 250),
            "mangoshake_m": ("🥭 ማንጎ ሼክ / Mango Shake (Medium)", 200),
            "mangoshake_l": ("🥭 ማንጎ ሼክ / Mango Shake (Large)", 250),
            "tropical_m": ("🍍 ትሮፒካል ሚክስ የጾም / Tropical Mix Fasting (Medium)", 200),
            "tropical_l": ("🍍 ትሮፒካል ሚክስ የጾም / Tropical Mix Fasting (Large)", 250),
        },
    },
    "icecream": {
        "title": "🍦 አይስክሬም / Ice Cream",
        "items": {
            "ice2": ("🍦 አይስክሬም 2 ስኩፕ / Ice Cream 2 Scoop (cup or cone)", 200),
            "icecombo": ("🍨 አይስክሬም ኮምቦ 7 ስኩፕ / Ice Cream Combo 7 Scoop", 500),
        },
    },
    "juice": {
        "title": "🧃 ጁስ / Normal Juice",
        "items": {
            "special": ("🌈 ስፔሻል ጁስ / Special Juice", 200),
            "mango": ("🥭 ማንጎ ጁስ / Mango Juice", 200),
            "papaya": ("🧡 ፓፓያ ጁስ / Papaya Juice", 200),
            "avocado": ("🥑 አቮካዶ ጁስ / Avocado Juice", 200),
            "spris": ("🥤 ስፕሪስ / Spris", 200),
        },
    },
    "mojito": {
        "title": "🍹 ሞጂቶ / Cold Drink Mojito",
        "items": {
            "m_straw": ("🍓 እንጆሪ ሞጂቶ / Strawberry Mojito", 300),
            "m_water": ("🍉 ሀብሀብ ሞጂቶ / Watermelon Mojito", 300),
            "m_pine": ("🍍 አናናስ ሞጂቶ / Pineapple Mojito", 300),
            "m_lemon": ("🍋 ክላሲክ ሎሚ ሞጂቶ / Classic Lemon Mojito", 300),
        },
    },
    "fruitpunch": {
        "title": "🍇 ፍሩት ፓንች / Fruit Punch",
        "items": {
            "fruit_punch": ("🍉 ፍሩት ፓንች / Fruit Punch", 250),
        },
    },
}

ICE_FLAVORS = (
    "🍧 Ice cream flavors / የአይስክሬም ጣዕሞች:\n"
    "🍓 Strawberry, 🍪 Oreo, 🍈 Passion Fruit, 🍫 Chocolate, "
    "🍋 Lemon, 🍦 Vanilla, ✨ Special Mix"
)

logging.basicConfig(level=logging.INFO)


def find_item(key):
    for cat in MENU.values():
        if key in cat["items"]:
            return cat["items"][key]
    return None


def main_keyboard():
    rows = [
        [InlineKeyboardButton(c["title"], callback_data=f"cat:{k}")]
        for k, c in MENU.items()
    ]
    return InlineKeyboardMarkup(rows)


def order_summary(order):
    total = 0
    lines = []
    for key, qty in order.items():
        item = find_item(key)
        if item:
            name, price = item
            total += price * qty
            lines.append(f"• {name} x{qty} = {price * qty} ETB")
    return total, lines


def item_screen(order, key):
    name, price = find_item(key)
    qty = order.get(key, 0)
    total, _ = order_summary(order)
    text = (
        f"{name}\n"
        f"{price} ETB x {qty} = {price * qty} ETB\n"
        f"{LINE}\n"
        f"🧾 ጠቅላላ / Total so far: {total} ETB\n\n"
        "ተጨማሪ ማዘዝ ይፈልጋሉ ወይስ ክፍያ?\n"
        "Would you like to order more, or pay?"
    )
    rows = [
        [
            InlineKeyboardButton("➖", callback_data=f"qty:{key}:-"),
            InlineKeyboardButton(f"{qty}x", callback_data="noop"),
            InlineKeyboardButton("➕", callback_data=f"qty:{key}:+"),
        ],
        [InlineKeyboardButton("🛒 ተጨማሪ ማዘዝ / Order more", callback_data="home")],
        [InlineKeyboardButton("💳 ክፍያ / Pay", callback_data="pay")],
        [InlineKeyboardButton("🗑 ሰርዝ / Cancel order", callback_data="cancel")],
    ]
    return text, InlineKeyboardMarkup(rows)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    name = update.effective_user.first_name or ""
    await update.message.reply_text(
        welcome_text(name), reply_markup=main_keyboard()
    )
