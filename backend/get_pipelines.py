import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("CLOSE_API_KEY")

if not API_KEY or API_KEY == "your_close_api_key_here":
    print("Error: CLOSE_API_KEY is missing or invalid in .env")
    exit(1)

url = "https://api.close.com/api/v1/pipeline/"
response = requests.get(url, auth=(API_KEY, ""))

if response.status_code == 200:
    data = response.json()
    pipelines = data.get("data", [])
    print("\n[SUCCESS] Successfully connected to Close.io!\n")
    print("Here are your Pipeline IDs:")
    print("=" * 50)
    if not pipelines:
        print("No pipelines found in this Close.io account.")
    for p in pipelines:
        print(f"Name: {p.get('name')}")
        print(f"ID:   {p.get('id')}")
        print("-" * 50)
else:
    print(f"Failed to fetch pipelines. Status: {response.status_code}")
    print(response.text)
