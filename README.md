# Volume Telegram Bot

A Telegram bot that checks up to 5000 coins on CoinMarketCap, lists those whose
24h trading volume rose by more than 100%, and adds them to a Google Sheet.

## Setup

1. Install the libraries: `pip install -r requirements.txt`
2. Get a Telegram token from BotFather and an API key from CoinMarketCap.
3. In Google Cloud, enable the Google Sheets API, create a service account and
   download its JSON key.
4. Share your Google Sheet with the service account's email as an **Editor**.
5. In your local copy, fill in `TELEGRAM_BOT_TOKEN`, `CMC_API_KEY`,
   `GOOGLE_SHEETS_CREDENTIALS_FILE` and `GOOGLE_SHEETS_ID`.
6. Run the bot: `python your_file_name.py`

Never commit real keys or the credentials JSON file.

## Commands

- `/start`: welcome message
- `/volumecheck`: find the coins and save them to the sheet

Results are added to `Sheet1`, with a header row on each run.
