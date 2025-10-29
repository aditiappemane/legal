import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def test_available_models():
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("ERROR: GEMINI_API_KEY not set in .env file")
            return False

        genai.configure(api_key=api_key)
        
        # List available models
        print("=== Available Gemini Models ===")
        for m in genai.list_models():
            print(f"- {m.name}: {m.description}")
        
        return True
        
    except Exception as e:
        print(f"ERROR: Failed to list models: {str(e)}")
        return False

if __name__ == "__main__":
    test_available_models()