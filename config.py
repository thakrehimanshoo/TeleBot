import os
from typing import List
from dotenv import load_dotenv

load_dotenv()  # loads .env file


# Bot Configuration
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


# Admin Configuration
#TODO : Hide PII
ADMIN_IDS: List[int] = [6542374898]  # Replace with actual admin user IDs

# Channel Configuration"
CHANNEL_ID = os.getenv("CHANNEL_ID")  # Replace with your channel ID or @username

# API Configuration
API_URL = "https://headsup.himanshoo.dev/api/notices"  # Replace with your API endpoint
API_TIMEOUT = 10.0

# Global variables for runtime configuration
_channel_id = CHANNEL_ID
_api_url = API_URL

def get_channel_id() -> str:
    return _channel_id

def set_channel_id(channel_id: str):
    global _channel_id
    _channel_id = channel_id

def get_api_url() -> str:
    return _api_url

def set_api_url(api_url: str):
    global _api_url
    _api_url = api_url