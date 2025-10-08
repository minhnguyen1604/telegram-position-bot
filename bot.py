import os
import math
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = os.getenv("TELEGRAM_TOKEN")

def calc_position_size(symbol, entry, sl, risk_amount):
    if symbol == "XAUUSD":
        contract_oz_per_lot = 100.0
        stop_distance = abs(entry - sl)
        risk_per_1lot = stop_distance * contract_oz_per_lot
        notional = entry * contract_oz_per_lot
    elif symbol in ("EURUSD", "GBPUSD"):
        pip_size = 0.0001
        pips = abs(entry - sl) / pip_size
        risk_per_1lot = pips * 10.0
        notional = entry * 100000
    elif symbol == "USDJPY":
        pip_size = 0.01
        pips = abs(entry - sl) / pip_size
        risk_per_1lot = pips * (1000 / entry)
        notional = 100000
    elif symbol == "BTCUSD":
        stop_distance = abs(entry - sl)
        risk_per_1lot = stop_distance
        notional = entry
    else:
        return "Sản phẩm không hỗ trợ."

    if risk_per_1lot <= 0:
        return "Không thể tính toán, kiểm tra lại dữ liệu."

    lots = risk_amount / risk_per_1lot
    lots_rounded = math.floor(lots / 0.01 + 1e-12) * 0.01

    return (
        f"Sản phẩm: {symbol}\n"
        f"Entry: {entry}, SL: {sl}\n"
        f"Rủi ro: {risk_amount} USD\n"
        f"Lot (chưa làm tròn): {lots:.4f}\n"
        f"Lot (làm tròn): {lots_rounded:.2f}\n"
        f"Giá trị vị thế ~ {lots_rounded * notional:,.2f} USD"
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Chào bạn! Gõ theo mẫu:\n"
        "/calc XAUUSD 2400 2350 100"
    )

async def calc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        symbol = context.args[0].upper()
        entry = float(context.args[1])
        sl = float(context.args[2])
        risk = float(context.args[3])
    except (IndexError, ValueError):
        await update.message.reply_text("Sai cú pháp. Dùng: /calc XAUUSD 2400 2350 100")
        return

    result = calc_position_size(symbol, entry, sl, risk)
    await update.message.reply_text(result)

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("calc", calc))
    app.run_polling()
