import os
from dotenv import load_dotenv

load_dotenv()  # reads .env and puts its values into the environment
key = os.environ.get("ANTHROPIC_API_KEY")
print("Key found" if key else "Key missing!")