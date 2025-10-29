import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def test_gemini():
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("ERROR: GEMINI_API_KEY not set in .env file")
            return False

        genai.configure(api_key=api_key)
        
        # Test with a simple generation task
        if hasattr(genai, "GenerativeModel"):
            model = genai.GenerativeModel('gemini-pro')
            resp = model.generate_content("Say hello!")
            print("Response from Gemini:", getattr(resp, 'text', str(resp)))
            print("SUCCESS: Gemini API is working!")
        return True
        
    except Exception as e:
        print(f"ERROR: Failed to test Gemini API: {str(e)}")
        return False

if __name__ == "__main__":
    test_gemini()