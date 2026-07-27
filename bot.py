import os
import logging
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Logging setup
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

# Safely fetch environment variables
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TOGETHER_API_KEY = os.getenv("TOGETHER_API_KEY", "").strip()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    welcome_text = (
        "👋 **Welcome to the AI Image Generator Bot!**\n\n"
        "Send me any text prompt, and I will generate a picture for you."
    )
    await update.message.reply_text(welcome_text, parse_mode="Markdown")

async def generate_image(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    prompt = update.message.text.strip()
    if not prompt:
        await update.message.reply_text("Please enter a valid text prompt!")
        return

    status_msg = await update.message.reply_text("🎨 Generating your image, please wait...")

    try:
        url = "https://api.together.xyz/v1/images/generations"
        headers = {
            "Authorization": f"Bearer {TOGETHER_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "black-forest-labs/FLUX.1-schnell",
            "prompt": prompt,
            "width": 1024,
            "height": 1024,
            "steps": 4,
            "n": 1,
            "response_format": "url"
        }

        response = requests.post(url, json=payload, headers=headers, timeout=60)
        data = response.json()

        if response.status_code == 200 and "data" in data and len(data["data"]) > 0:
            image_url = data["data"][0]["url"]
            await update.message.reply_photo(
                photo=image_url,
                caption=f"✨ **Prompt:** {prompt}",
                parse_mode="Markdown"
            )
            await status_msg.delete()
        else:
            err_msg = data.get("error", {}).get("message", "Generation failed.")
            await status_msg.edit_text(f"❌ Error: {err_msg}")

    except Exception as e:
        logging.error(f"Generation error: {e}")
        await status_msg.edit_text("❌ Failed to process generation request.")

def main():
    if not TELEGRAM_BOT_TOKEN or not TOGETHER_API_KEY:
        logging.error("CRITICAL: Missing TELEGRAM_BOT_TOKEN or TOGETHER_API_KEY!")
        return

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, generate_image))

    logging.info("Bot is live!")
    app.run_polling()

if __name__ == "__main__":
    main()
