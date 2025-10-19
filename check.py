import requests
import json
import datetime
import os
from typing import Dict, Any

def make_api_call() -> Dict[Any, Any]:
    """Make API call to OpenRouter and return response data."""
    try:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": "Bearer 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",
                "Content-Type": "application/json",
                # "HTTP-Referer": "<YOUR_SITE_URL>", # Optional. Site URL for rankings on openrouter.ai.
                # "X-Title": "<YOUR_SITE_NAME>", # Optional. Site title for rankings on openrouter.ai.
            },
            data=json.dumps({
                "model": "openai/gpt-4-turbo:online", # Optional
                "messages": [
                    {
                        "role": "user",
                        "content": "Why is crypto down now?"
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

def save_response_to_file(response_data: Dict[Any, Any], filename: str = None) -> str:
    """Save API response to a human-readable JSON file."""
    if filename is None:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"api_response_{timestamp}.json"
    
    # Create responses directory if it doesn't exist
    os.makedirs("responses", exist_ok=True)
    filepath = os.path.join("responses", filename)
    
    # Add metadata to the response
    response_with_metadata = {
        "timestamp": datetime.datetime.now().isoformat(),
        "api_endpoint": "https://openrouter.ai/api/v1/chat/completions",
        "response_data": response_data
    }
    
    # Save with pretty printing for human readability
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(response_with_metadata, f, indent=2, ensure_ascii=False)
    
    return filepath

def print_response_summary(response_data: Dict[Any, Any]):
    """Print a human-readable summary of the API response."""
    print("\n" + "="*60)
    print("API RESPONSE SUMMARY")
    print("="*60)
    
    if "error" in response_data:
        print(f" Error: {response_data['error']}")
        return
    
    # Extract and display the main content
    if "choices" in response_data and len(response_data["choices"]) > 0:
        content = response_data["choices"][0].get("message", {}).get("content", "No content")
        print(f" AI Response:")
        print("-" * 40)
        print(content)
        print("-" * 40)
    
    # Display model and usage info
    if "model" in response_data:
        print(f" Model: {response_data['model']}")
    
    if "usage" in response_data:
        usage = response_data["usage"]
        print(f"📈 Usage: {usage.get('prompt_tokens', 0)} prompt tokens, "
              f"{usage.get('completion_tokens', 0)} completion tokens, "
              f"{usage.get('total_tokens', 0)} total tokens")
    
    print("="*60)

def main():
    """Main function to make API call and save response."""
    print("🚀 Making API call to OpenRouter...")
    
    # Make the API call
    response_data = make_api_call()
    
    # Print human-readable summary
    print_response_summary(response_data)
    
    # Save to file
    if "error" not in response_data:
        filepath = save_response_to_file(response_data)
        print(f"💾 Response saved to: {filepath}")
    else:
        print("❌ No response saved due to error")

if __name__ == "__main__":
    main()
 
