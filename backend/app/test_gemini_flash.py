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

        # Test with an older/generic Gemini Flash model name used previously
        if hasattr(genai, "GenerativeModel"):
            model = genai.GenerativeModel('models/gemini-1.0-pro')
            resp = model.generate_content("Tell me about legal documents.")
            print("Response (GenerativeModel):", getattr(resp, 'text', str(resp)))

        # Test embedding endpoint if available
        if hasattr(genai, "embeddings") and hasattr(genai.embeddings, "create"):
            embedding = genai.embeddings.create(
                model="models/gemini-1.0-embedding-001",
                text="Test embedding generation"
            )
            print("Embedding generation successful!")
            if hasattr(embedding, 'embedding'):
                print(f"Embedding length: {len(embedding.embedding)}")

        return True
    except Exception as e:
        print(f"ERROR: Failed to test Gemini Flash API: {str(e)}")
        return False

if __name__ == "__main__":
    test_gemini_flash()