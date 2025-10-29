import os
import asyncio
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

async def test_gemini_api():
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("ERROR: GEMINI_API_KEY not set in .env file")
            return False

        genai.configure(api_key=api_key)
        
        # Test the embedding functionality
        if hasattr(genai, "embeddings") and hasattr(genai.embeddings, "create"):
            response = genai.embeddings.create(
                model="textembedding-gecko-001",
                text="Test embedding generation"
            )
            if response and len(response) > 0:
                print("SUCCESS: Gemini API is working correctly!")
                print(f"Generated embedding of length: {len(response)}")
                return True
        
        print("ERROR: Could not find embeddings.create method")
        return False
        
    except Exception as e:
        print(f"ERROR: Failed to test Gemini API: {str(e)}")
        return False

if __name__ == "__main__":
    asyncio.run(test_gemini_api())