from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import requests
import os
from telegram import Bot
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Config
PIPELINE_URL = 'http://127.0.0.1:5000/pipeline/complete'
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', '8578715831:AAHbx1eoQcTVu2DRoN5YKE3bW22Wc4E5mpE')
CHAT_ID = os.getenv('CHAT_ID', '123456789')

scheduler = BackgroundScheduler()

async def send_telegram(message):
    try:
        bot = Bot(token=TELEGRAM_TOKEN)
        await bot.send_message(chat_id=CHAT_ID, text=message)
    except Exception as e:
        logger.error(f"Telegram error: {e}")

def run_pipeline():
    """Run daily at 9 AM"""
    try:
        logger.info("[Scheduler] Running pipeline...")
        
        response = requests.post(
            PIPELINE_URL,
            json={'vertical': 'apk download', 'seed': 'apkmirror.com'},
            timeout=120
        ).json()
        
        message = f"""
✅ Daily Discovery Complete

📊 Discovered: {response['total_discovered']}
🎯 Processed: {response['processed']}

Results:
"""
        for r in response['results'][:5]:
            message += f"\n• {r['domain']}\n  📧 {r['email']}"
        
        message += "\n\n⏰ Next: Tomorrow 9 AM"
        
        asyncio.run(send_telegram(message))
        logger.info("[Scheduler] ✅ Complete!")
        
    except Exception as e:
        logger.error(f"[Scheduler] Error: {str(e)}")
        asyncio.run(send_telegram(f"❌ Pipeline failed: {str(e)}"))

scheduler.add_job(
    run_pipeline,
    CronTrigger(hour=9, minute=0),
    id='daily_pipeline'
)

scheduler.start()
logger.info("🚀 Scheduler running - Daily at 9 AM")

if __name__ == '__main__':
    try:
        while True:
            pass
    except KeyboardInterrupt:
        scheduler.shutdown()
