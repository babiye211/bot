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


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # Owner buttons: confirm or reject a payment
    if data.startswith("ok:") or data.startswith("no:"):
        if query.from_user.id != OWNER_ID:
            return
        action, customer_id = data.split(":")
        customer_id = int(customer_id)
        if action == "ok":
            await context.bot.send_message(
                chat_id=customer_id,
                text=(
                    "✅ ክፍያዎ ተረጋግጧል! ትዕዛዝዎ እየተዘጋጀ ነው።\n"
                    "Payment confirmed! Your order is being prepared.\n\n"
                    "🍦 ተጨማሪ ማዘዝ ከፈለጉ ሜኑ ይምረጡ / Order more from the menu:"
                ),
                reply_markup=main_keyboard(),
            )
            mark = "✅ ተረጋግጧል / Confirmed"
        else:
            await context.bot.send_message(
                chat_id=customer_id,
                text=(
                    "❌ ክፍያዎ አልተረጋገጠም። እባክዎ ትክክለኛ ደረሰኝ ይላኩ ወይም ያግኙን።\n"
                    "Payment could not be confirmed. Please contact us.\n\n"
                    "🔁 እንደገና ለመጀመር ሜኑ ይምረጡ / Start again from the menu:"
                ),
                reply_markup=main_keyboard(),
            )
            mark = "❌ ውድቅ / Rejected"
        old = query.message.caption or ""
        await query.edit_message_caption(caption=f"{old}\n\n{mark}")
        return

    order = context.user_data.setdefault("order", {})

    if data == "home":
        context.user_data["step"] = None
        name = query.from_user.first_name or ""
        await query.edit_message_text(
            welcome_text(name), reply_markup=main_keyboard()
        )

    elif data == "cancel":
        context.user_data.clear()
        await query.edit_message_text(
            "🗑 ትዕዛዝዎ ተሰርዟል / Order cancelled.\n\n" + welcome_text(),
            reply_markup=main_keyboard(),
        )

    elif data.startswith("cat:"):
        cat_key = data.split(":", 1)[1]
        cat = MENU[cat_key]
        rows = [
            [InlineKeyboardButton(f"{name} - {price} ETB", callback_data=f"pick:{k}")]
            for k, (name, price) in cat["items"].items()
        ]
        rows.append([InlineKeyboardButton("« ወደ ሜኑ / Back", callback_data="home")])
        text = cat["title"]
        if cat_key == "icecream":
            text += "\n\n" + ICE_FLAVORS
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(rows))

    elif data.startswith("pick:"):
        key = data.split(":", 1)[1]
        if not find_item(key):
            return
        order[key] = order.get(key, 0) + 1
        text, kb = item_screen(order, key)
        await query.edit_message_text(text, reply_markup=kb)

    elif data.startswith("qty:"):
        _, key, sign = data.split(":")
        if not find_item(key):
            return
        qty = order.get(key, 0) + (1 if sign == "+" else -1)
        if qty <= 0:
            order.pop(key, None)
            total, _ = order_summary(order)
            await query.edit_message_text(
                f"🗑 ተወግዷል / Removed.\n\n🧾 ጠቅላላ / Total so far: {total} ETB",
                reply_markup=main_keyboard(),
            )
            return
        order[key] = qty
        text, kb = item_screen(order, key)
        await query.edit_message_text(text, reply_markup=kb)

    elif data == "noop":
        pass

    elif data == "pay":
        total, lines = order_summary(order)
        if not lines:
            await query.edit_message_text(
                "⚠ እባክዎ መጀመሪያ ይምረጡ / Please choose an item first.",
                reply_markup=main_keyboard(),
            )
            return
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🏃 እራሴ እወስዳለሁ / I will pick it up", callback_data="mode:pickup")],
            [InlineKeyboardButton("🛵 በዴሊቨሪ ላክልኝ / Send by delivery", callback_data="mode:delivery")],
        ])
        await query.edit_message_text(
            "እራስዎ መጥተው ይወስዳሉ ወይስ በዴሊቨሪ ይላክልዎ?\n"
            "Will you pick it up yourself, or should we deliver it?",
            reply_markup=kb,
        )

    elif data == "mode:pickup":
        context.user_data["mode"] = "pickup"
        context.user_data["courier"] = None
        await ask_phone(query, context)

    elif data == "mode:delivery":
        context.user_data["mode"] = "delivery"
        rows = [
            [InlineKeyboardButton(label, callback_data=f"courier:{k}")]
            for k, (label, phone) in DELIVERY.items()
        ]
        rows.append([InlineKeyboardButton("« ወደ ኋላ / Back", callback_data="pay")])
        await query.edit_message_text(
            "🛵 የዴሊቨሪ ሰው ይምረጡ / Choose your delivery person:",
            reply_markup=InlineKeyboardMarkup(rows),
        )

    elif data.startswith("courier:"):
        ckey = data.split(":", 1)[1]
        if ckey not in DELIVERY:
            return
        context.user_data["courier"] = ckey
        await ask_phone(query, context)


async def ask_phone(query, context):
    context.user_data["step"] = "phone"
    await query.edit_message_text("📞 ስልክ ቁጥርዎን ለማጋራት ከታች ያለውን ቁልፍ ይጫኑ።")
    kb = ReplyKeyboardMarkup(
        [[KeyboardButton("📞 ስልክ አጋራ / Share contact", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await context.bot.send_message(
        chat_id=query.from_user.id,
        text=(
            "📞 ስልክ ቁጥርዎን ለማጋራት ቁልፉን ይጫኑ፣ ወይም ቁጥሩን ይጻፉ።\n"
            "Tap the button to share your phone number, or type it."
        ),
        reply_markup=kb,
    )


async def ask_address(update, context, phone):
    context.user_data["phone"] = phone
    if context.user_data.get("mode") == "pickup":
        context.user_data["address"] = "Pickup"
        await show_summary(update, context)
        return
    context.user_data["step"] = "address"
    await update.message.reply_text(
        "📍 አድራሻዎን ይጻፉ።\nPlease type your delivery address.",
        reply_markup=ReplyKeyboardRemove(),
    )


async def show_summary(update, context):
    context.user_data["step"] = "receipt"
    total, lines = order_summary(context.user_data.get("order", {}))
    if context.user_data.get("mode") == "pickup":
        how = "🏃 እራሴ እወስዳለሁ / Self pickup"
    else:
        label, cphone = DELIVERY[context.user_data["courier"]]
        how = f"{label} ({cphone})"
    await update.message.reply_text(
        "🧾 ትዕዛዝዎ / Your order:\n"
        + LINE + "\n"
        + "\n".join(lines)
        + f"\n{LINE}\n💰 ጠቅላላ / Total: {total} ETB\n"
        f"📦 {how}\n"
        f"📞 ስልክ / Phone: {context.user_data['phone']}\n"
        f"📍 አድራሻ / Address: {context.user_data['address']}\n\n"
        f"💳 ክፍያ / Payment:\n{PAYMENT_INFO}\n\n"
        "📸 ከከፈሉ በኋላ የደረሰኙን ፎቶ ይላኩ።\n"
        "After paying, please send a photo of the receipt.",
        reply_markup=ReplyKeyboardRemove(),
    )


async def on_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("step") != "phone":
        return
    await ask_address(update, context, update.message.contact.phone_number)


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    step = context.user_data.get("step")
    text = update.message.text.strip()

    if step == "phone":
        digits = text.replace(" ", "").replace("+", "").replace("-", "")
        if not digits.isdigit() or len(digits) < 9:
            await update.message.reply_text(
                "⚠ ትክክለኛ ስልክ ቁጥር ይጻፉ።\nPlease type a valid phone number."
            )
            return
        await ask_address(update, context, text)

    elif step == "address":
        if len(text) < 3:
            await update.message.reply_text(
                "⚠ ትክክለኛ አድራሻ ይጻፉ።\nPlease type a valid address."
            )
            return
        context.user_data["address"] = text
        await show_summary(update, context)

    elif step == "receipt":
        await update.message.reply_text(
            "📸 እባክዎ የደረሰኙን ፎቶ ይላኩ።\nPlease send the receipt as a photo."
        )

    else:
        await update.message.reply_text("👋 /start")


async def on_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("step") != "receipt":
        await update.message.reply_text("👋 /start")
        return
    order = context.user_data.get("order", {})
    total, lines = order_summary(order)
    if not lines:
        await update.message.reply_text("👋 /start")
        return
    user = update.effective_user
    if context.user_data.get("mode") == "pickup":
        how = "Self pickup"
    else:
        label, cphone = DELIVERY[context.user_data["courier"]]
        how = f"{label} {cphone}"
    caption = (
        "🔔 አዲስ ትዕዛዝ / New order\n"
        f"👤 From: {user.full_name} (@{user.username}) id {user.id}\n"
        f"📞 Phone: {context.user_data.get('phone')}\n"
        f"📍 Address: {context.user_data.get('address')}\n"
        f"📦 {how}\n\n"
        + "\n".join(lines)
        + f"\n\n💰 Total: {total} ETB"
    )
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ አረጋግጥ / Confirm", callback_data=f"ok:{user.id}"),
        InlineKeyboardButton("❌ ውድቅ / Reject", callback_data=f"no:{user.id}"),
    ]])
    await context.bot.send_photo(
        chat_id=OWNER_ID,
        photo=update.message.photo[-1].file_id,
        caption=caption,
        reply_markup=kb,
    )
    await update.message.reply_text(
        "🙏 አመሰግናለሁ! ደረሰኝዎ ተልኳል፣ ክፍያው እስኪረጋገጥ ይጠብቁ።\n"
        "Thank you! Receipt sent, please wait for payment confirmation."
    )
    context.user_data.clear()


def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.CONTACT, on_contact))
    app.add_handler(MessageHandler(filters.PHOTO, on_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    app.run_polling()


if __name__ == "__main__":
    main()
