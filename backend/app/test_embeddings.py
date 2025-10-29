import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def test_gemini_flash():
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("ERROR: GEMINI_API_KEY not set in .env file")
            return False

        genai.configure(api_key=api_key)
        
        print("\n=== Testing Embeddings ===")
        embedding = genai.embeddings.create(
            model="models/embedding-001",
            text="Test embedding generation"
        )
        print("Embedding generation successful!")
        if hasattr(embedding, 'embedding'):
            print(f"Embedding length: {len(embedding.embedding)}")
        
        return True
        
    except Exception as e:
        print(f"ERROR: Failed to test Gemini API: {str(e)}")
        return False

if __name__ == "__main__":
    test_gemini_flash()