import os
import math
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = os.getenv("TELEGRAM_TOKEN")

def calc_position_size(symbol, entry, sl, risk_amount):
    """Tính toán khối lượng giao dịch và trả về nội dung chi tiết"""
    if symbol == "XAUUSD":
        contract_oz_per_lot = 100.0
        stop_distance = abs(entry - sl)
        risk_per_1lot_usd = stop_distance * contract_oz_per_lot
        notional_per_lot_usd = entry * contract_oz_per_lot

    elif symbol in ("EURUSD", "GBPUSD"):
        pip_size = 0.0001
        pips = abs(entry - sl) / pip_size
        risk_per_1lot_usd = pips * 10.0
        notional_per_lot_usd = entry * 100000.0

    elif symbol == "USDJPY":
        pip_size = 0.01
        pips = abs(entry - sl) / pip_size
        risk_per_1lot_usd = pips * (1000.0 / entry)
        notional_per_lot_usd = 100000.0

    elif symbol == "BTCUSD":
        risk_per_1lot_usd = abs(entry - sl)
        notional_per_lot_usd = entry * 1.0

    elif symbol == "NAS100":
        # NAS100 CFD: 1 lot = 1 USD / point
        risk_per_1lot_usd = abs(entry - sl) * 1.0
        notional_per_lot_usd = entry * 1.0

    elif symbol == "USOIL":
        # USOIL CFD: 1 lot = 1000 barrels
        contract_barrels_per_lot = 1000.0
        risk_per_1lot_usd = abs(entry - sl) * contract_barrels_per_lot
        notional_per_lot_usd = entry * contract_barrels_per_lot

    else:
        return "❌ Sản phẩm không hỗ trợ."

    if risk_per_1lot_usd <= 0:
        return "❌ Không thể tính toán, kiểm tra lại dữ liệu."

    # Xác định loại lệnh
    trade_type = "LONG" if sl < entry else "SHORT"
    stop_distance = abs(entry - sl)
    risk_pct = (stop_distance / entry) * 100

    # Tính khối lượng lệnh
    lots_raw = risk_amount / risk_per_1lot_usd
    lots_rounded = math.floor(lots_raw / 0.01 + 1e-12) * 0.01
    notional_usd_raw = lots_raw * notional_per_lot_usd
    notional_usd_rounded = lots_rounded * notional_per_lot_usd

    # Format kết quả chi tiết (gửi lên Telegram)
    result = (
        "=== KẾT QUẢ ===\n"
        f"1) Sản phẩm trade:        {symbol}\n"
        f"2) Loại vị thế:           {trade_type}\n"
        f"3) Giá mở lệnh (Entry):   {entry}\n"
        f"4) Giá dừng lỗ (SL):      {sl}\n"
        f"5) Khoảng cách Entry→SL:  {stop_distance:.2f} ({risk_pct:.2f}%)\n"
        f"6) Rủi ro:                {risk_amount} USD\n"
        f"7) Lot chưa làm tròn:     {lots_raw:.4f}\n"
        f"8) Lot làm tròn xuống:    {lots_rounded:.2f}\n"
        f"9) Giá trị vị thế (trước làm tròn):  {notional_usd_raw:,.2f} USD\n"
        f"10) Giá trị vị thế (sau làm tròn):   {notional_usd_rounded:,.2f} USD"
    )

    return result


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Chào bạn! Gõ theo mẫu để tính khối lượng giao dịch:\n"
        "`/calc XAUUSD 2400 2350 100`\n"
        "`/calc NAS100 15000 14950 100`\n"
        "`/calc USOIL 75.50 74.80 100`",
        parse_mode="Markdown"
    )


async def calc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        symbol = context.args[0].upper()
        entry = float(context.args[1])
        sl = float(context.args[2])
        risk = float(context.args[3])
    except (IndexError, ValueError):
        await update.message.reply_text(
            "⚠️ Sai cú pháp.\nDùng: `/calc XAUUSD 2400 2350 100`",
            parse_mode="Markdown"
        )
        return

    result = calc_position_size(symbol, entry, sl, risk)
    await update.message.reply_text(f"```\n{result}\n```", parse_mode="Markdown")


if __name__ == "__main__":
    print("🚀 Bot đang khởi động...")
    print(f"🔑 TELEGRAM_TOKEN = {TOKEN[:10]}..." if TOKEN else "❌ Không tìm thấy TELEGRAM_TOKEN!")
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("calc", calc))
    app.run_polling()
