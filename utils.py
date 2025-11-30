import httpx
import json
from typing import Dict, Any, List, Union
from config import get_api_url, API_TIMEOUT

def is_admin(user_id: int) -> bool:
    """Check if user is an admin"""
    from config import ADMIN_IDS
    return user_id in ADMIN_IDS

async def fetch_api_data(url: str = None) -> Dict[str, Any]:
    """
    Fetch data from API endpoint
    
    Args:
        url: Optional custom URL, uses config URL if not provided
        
    Returns:
        JSON data from API
        
    Raises:
        httpx.HTTPError: If request fails
    """
    api_url = url or get_api_url()
    
    async with httpx.AsyncClient() as client:
        response = await client.get(api_url, timeout=API_TIMEOUT)
        response.raise_for_status()
        return response.json()

def format_message(data: Union[Dict, List]) -> str:
    """
    Format JSON data from your 'notices' API into a readable Telegram message.
    
    Args:
        data: JSON data from API (dict or list)
        
    Returns:
        Formatted HTML message string
    """
    try:
        # Case 1: List of notices
        if isinstance(data, list):
            message = "<b>📢 Latest Notices</b>\n\n"

            for item in data[:5]:  # Only top 5
                company     = item.get("company", "Unknown Company")
                notice_type = item.get("type", "N/A")
                category    = item.get("category", "N/A")
                notice_time = item.get("notice_time", "N/A")
                notice_id   = item.get("id", "N/A")

                message += (
                    f"• <b>{company}</b>\n"
                    f"  <i>{notice_type} | {category}</i>\n"
                    f"  🕒 {notice_time}\n"
                    f"  🔗 ID: {notice_id}\n\n"
                )

        # Case 2: Single object
        else:
            message = "<b>📢 Notice</b>\n\n"
            for key, value in data.items():
                message += f"<b>{key.capitalize()}:</b> {value}\n"

        return message

    except Exception:
        # Fallback to raw JSON (safe)
        return f"<b>Raw Data:</b>\n<pre>{json.dumps(data, indent=2)}</pre>"


def validate_channel_id(channel_id: str) -> bool:
    """
    Validate channel ID format
    
    Args:
        channel_id: Channel ID to validate
        
    Returns:
        True if valid format, False otherwise
    """
    # Channel ID should start with @ or be a numeric ID starting with -100
    if channel_id.startswith('@'):
        return len(channel_id) > 1
    elif channel_id.startswith('-100'):
        return channel_id[1:].isdigit()
    elif channel_id.lstrip('-').isdigit():
        return True
    return False

def validate_url(url: str) -> bool:
    """
    Validate URL format
    
    Args:
        url: URL to validate
        
    Returns:
        True if valid format, False otherwise
    """
    return url.startswith('http://') or url.startswith('https://')