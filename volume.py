import os
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from google.oauth2 import service_account
from googleapiclient.discovery import build

# Set up your API keys and tokens
TELEGRAM_BOT_TOKEN = ''
CMC_API_KEY = 'f'
GOOGLE_SHEETS_CREDENTIALS_FILE = ''
GOOGLE_SHEETS_ID = ''

# Set up Google Sheets API
creds = service_account.Credentials.from_service_account_file(
    GOOGLE_SHEETS_CREDENTIALS_FILE, scopes=['https://www.googleapis.com/auth/spreadsheets']
)
sheets_service = build('sheets', 'v4', credentials=creds)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Welcome! Use /volumecheck to get coins with over 100% volume increase.")

async def volume_check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        url = 'https://pro-api.coinmarketcap.com/v1/cryptocurrency/listings/latest'
        parameters = {
            'start': '1',
            'limit': '5000',
            'convert': 'USD'
        }
        headers = {
            'Accepts': 'application/json',
            'X-CMC_PRO_API_KEY': CMC_API_KEY,
        }
        response = requests.get(url, headers=headers, params=parameters)
        data = response.json()
        high_volume_coins = []
        for coin in data['data']:
            if coin['quote']['USD']['volume_change_24h'] > 100:
                high_volume_coins.append([
                    coin['name'],
                    coin['symbol'],
                    coin['quote']['USD']['volume_change_24h'],
                    coin['quote']['USD']['volume_24h']  # Add total volume
                ])

        if high_volume_coins:
            # Send to Telegram
            message = "Coins with over 100% volume increase in the last 24 hours:\n\n"
            for coin in high_volume_coins:
                coin_message = f"{coin[0]} ({coin[1]}): {coin[2]:.2f}% increase, Total Volume: ${coin[3]:,.2f}\n"
                if len(message) + len(coin_message) > 4000:
                    await update.message.reply_text(message)
                    message = ""
                message += coin_message
            if message:
                await update.message.reply_text(message)

            # Send to Google Sheets
            sheet = sheets_service.spreadsheets()
            result = sheet.values().append(
                spreadsheetId=GOOGLE_SHEETS_ID,
                range='Sheet1!A1',  # Adjust this to your sheet name and starting cell
                valueInputOption='USER_ENTERED',
                insertDataOption='INSERT_ROWS',
                body={'values': [['Name', 'Symbol', 'Volume Change 24h', 'Total Volume 24h']] + high_volume_coins}
            ).execute()
            await update.message.reply_text(f"Data has been sent to Google Sheets. {result.get('updates').get('updatedCells')} cells updated.")
        else:
            await update.message.reply_text("No coins found with over 100% volume increase in the last 24 hours.")
    except Exception as e:
        error_message = f"An error occurred: {str(e)}"
        print(error_message)  # This will print the error to your console
        await update.message.reply_text(f"Sorry, an error occurred while processing your request: {str(e)}")

def main():
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("volumecheck", volume_check))
    application.run_polling()

if __name__ == '__main__':
    main()
