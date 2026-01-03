import requests
import os

API_KEY = os.getenv("BING_API_KEY")  # or Google Custom Search API key
SEARCH_URL = "https://api.bing.microsoft.com/v7.0/search"

def search_google(query: str):
    if not API_KEY:
        return {"source": "web", "answer": "Web search API key not set."}

    headers = {"Ocp-Apim-Subscription-Key": API_KEY}
    params = {"q": query, "count": 1}
    try:
        response = requests.get(SEARCH_URL, headers=headers, params=params)
        data = response.json()
        if "webPages" in data and "value" in data["webPages"]:
            top = data["webPages"]["value"][0]
            return {"source": "web", "answer": top["snippet"]}
        return {"source": "web", "answer": "No results found."}
    except Exception as e:
        return {"source": "web", "answer": f"Search error: {e}"}
