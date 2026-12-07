
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("API key not found in .env")

else:
    try:
        print("Connecting to Gemini 2.5 Flash...")

        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=60000
            )
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents="Write a professional 3-sentence cold email for an AI/ML internship applicant."
        )

        print("\nGemini connection successful!")
        print("\nGenerated email:\n")
        print(response.text)

        client.close()

    except Exception as error:
        print("\nGemini request failed:")
        print(error)
