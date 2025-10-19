import requests
import json
import datetime
import os
import time
from typing import Dict, Any, Optional

TELEGRAM_TOKEN = "8219279644:AAEGleGX06AGrRndEmaj8SJGadNI-ARcmgY"
OPENROUTER_TOKEN = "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"

def get_character_count(text: str) -> int:
    """Get the number of characters in a given text."""
    return len(text)

def make_api_call(content: str) -> Dict[Any, Any]:
    """Make API call to OpenRouter and return response data."""
    try:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_TOKEN}",
                "Content-Type": "application/json",
            },
            data=json.dumps({
                "model": "openai/gpt-4-turbo:online",
                "messages": [
                    {
                        "role": "user",
                        "content": content
                    }
                ]
            })
        )
        
        # Check if request was successful
        response.raise_for_status()
        return response.json()
        
    except requests.exceptions.RequestException as e:
        print(f"Error making API request: {e}")
        return {"error": str(e)}
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON response: {e}")
        return {"error": f"Invalid JSON response: {e}"}

def format_api_response_for_telegram(response_data: Dict[Any, Any]) -> str:
    """Format API response summary for Telegram display."""
    if "error" in response_data:
        return f"❌ <b>API Error:</b> {response_data['error']}"
    
    # Extract and format the main content
    if "choices" in response_data and len(response_data["choices"]) > 0:
        content = response_data["choices"][0].get("message", {}).get("content", "No content")
        
        # Create formatted response
        response = f"🤖 <b>AI Response:</b>\n\n"
        response += f"{content}\n\n"
        
        # Add model and usage info
        if "model" in response_data:
            response += f"📊 <b>Model:</b> {response_data['model']}\n"
        
        if "usage" in response_data:
            usage = response_data["usage"]
            response += f"📈 <b>Usage:</b> {usage.get('prompt_tokens', 0)} prompt tokens, "
            response += f"{usage.get('completion_tokens', 0)} completion tokens, "
            response += f"{usage.get('total_tokens', 0)} total tokens\n"
        
        response += f"\n⏰ <i>Generated at: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>"
        
        return response
    else:
        return "❌ <b>No response content found</b>"

def send_message_to_telegram(chat_id: str, message: str) -> Dict[Any, Any]:
    """Send a message to a Telegram chat."""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        
        payload = {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "HTML"
        }
        
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
        
    except requests.exceptions.RequestException as e:
        print(f"Error sending message to Telegram: {e}")
        return {"error": str(e)}
    except json.JSONDecodeError as e:
        print(f"Error parsing Telegram response: {e}")
        return {"error": f"Invalid JSON response: {e}"}

def get_updates(offset: int = None) -> Dict[Any, Any]:
    """Get updates from Telegram bot."""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates"
        params = {}
        if offset:
            params["offset"] = offset
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
        
    except requests.exceptions.RequestException as e:
        print(f"Error getting updates from Telegram: {e}")
        return {"error": str(e)}
    except json.JSONDecodeError as e:
        print(f"Error parsing Telegram updates: {e}")
        return {"error": f"Invalid JSON response: {e}"}

def save_telegram_response(response_data: Dict[Any, Any], filename: str = None) -> str:
    """Save Telegram response to a human-readable JSON file."""
    if filename is None:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"telegram_response_{timestamp}.json"
    
    # Create responses directory if it doesn't exist
    os.makedirs("responses", exist_ok=True)
    filepath = os.path.join("responses", filename)
    
    # Add metadata to the response
    response_with_metadata = {
        "timestamp": datetime.datetime.now().isoformat(),
        "telegram_endpoint": "https://api.telegram.org/bot",
        "response_data": response_data
    }
    
    # Save with pretty printing for human readability
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(response_with_metadata, f, indent=2, ensure_ascii=False)
    
    return filepath

def process_message(message_data: Dict[Any, Any]) -> Optional[str]:
    """Process incoming message and return AI response."""
    try:
        if "message" not in message_data:
            return None
            
        message = message_data["message"]
        
        # Extract text from message
        if "text" not in message:
            return "Please send me a text message to get an AI response!"
        
        text = message["text"]
        
        # Show that we're processing the request
        print(f"🔄 Processing AI request: {text[:50]}...")
        
        # Make API call with the user's text as content
        api_response = make_api_call(text)
        
        # Format the response for Telegram
        formatted_response = format_api_response_for_telegram(api_response)
        
        # Save the API response to file
        if "error" not in api_response:
            save_telegram_response(api_response, f"ai_response_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        
        return formatted_response
        
    except Exception as e:
        print(f"Error processing message: {e}")
        return f"Sorry, I encountered an error processing your message: {str(e)}"

def log_message(message_data: Dict[Any, Any]):
    """Log incoming message for debugging."""
    try:
        if "message" in message_data:
            message = message_data["message"]
            chat_id = message.get("chat", {}).get("id", "unknown")
            user_id = message.get("from", {}).get("id", "unknown")
            username = message.get("from", {}).get("username", "unknown")
            text = message.get("text", "no text")
            
            print(f"📨 Message from @{username} (ID: {user_id}) in chat {chat_id}: {text[:50]}...")
            
    except Exception as e:
        print(f"Error logging message: {e}")

def run_ai_response_bot():
    """Run the Telegram bot that provides AI responses to messages."""
    print("🤖 Starting AI Response Bot...")
    print("="*60)
    print("Bot is now listening for messages...")
    print("Send any text message to your bot to get an AI response!")
    print("Press Ctrl+C to stop the bot")
    print("="*60)
    
    last_update_id = 0
    
    try:
        while True:
            # Get updates from Telegram
            updates = get_updates(offset=last_update_id + 1)
            
            if "error" in updates:
                print(f"❌ Error getting updates: {updates['error']}")
                time.sleep(5)
                continue
            
            if "result" not in updates or not updates["result"]:
                time.sleep(2)
                continue
            
            # Process each update
            for update in updates["result"]:
                update_id = update.get("update_id", 0)
                last_update_id = max(last_update_id, update_id)
                
                # Log the incoming message
                log_message(update)
                
                # Process the message
                response_text = process_message(update)
                
                if response_text:
                    # Get chat ID from the message
                    chat_id = update.get("message", {}).get("chat", {}).get("id")
                    
                    if chat_id:
                        # Send response
                        result = send_message_to_telegram(str(chat_id), response_text)
                        
                        if "error" not in result:
                            print(f"✅ Response sent successfully to chat {chat_id}")
                            # Save the response
                            save_telegram_response(result, f"bot_response_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
                        else:
                            print(f"❌ Failed to send response: {result['error']}")
                    else:
                        print("⚠️ No chat ID found in message")
            
            # Small delay to avoid overwhelming the API
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

def main():
    """Main function to run the AI response bot."""
    print("🚀 Telegram AI Response Bot")
    print("="*60)
    print("This bot will respond to any text message with AI-generated responses.")
    print("Make sure your bot is set up and you've sent it a message first!")
    print("="*60)
    
    # Test the bot connection
    test_updates = get_updates()
    if "error" in test_updates:
        print(f"❌ Cannot connect to Telegram API: {test_updates['error']}")
        print("Please check your bot token and internet connection.")
        return
    
    print("✅ Successfully connected to Telegram API")
    
    # Start the bot
    run_ai_response_bot()

if __name__ == "__main__":
    main()
