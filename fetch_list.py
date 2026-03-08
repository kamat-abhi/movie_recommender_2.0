import os
import requests
import pandas as pd
from tqdm import tqdm
import time
from dotenv import load_dotenv

load_dotenv()

# We use the LONG v4 token here
API_TOKEN = os.getenv("TMDB_API_KEY")
BASE_URL = "https://api.themoviedb.org/3/discover/movie"

if not API_TOKEN:
    raise RuntimeError("❌ TMDB_API_TOKEN missing from .env file")

# Setup the Session (This handles the Bearer Token automatically for every request)
session = requests.Session()
session.headers.update({
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json;charset=utf-8"
})

def fetch_movies_by_year(year):
    yearly_movies = []
    page = 1
    
    while True:
        params = {
            "with_origin_country": "IN",
            "primary_release_date.gte": f"{year}-01-01",
            "primary_release_date.lte": f"{year}-12-31",
            "page": page,
            "sort_by": "primary_release_date.asc"
        }

        try:
            response = session.get(BASE_URL, params=params, timeout=15)
            
            if response.status_code == 401:
                print(f"\n Error 401: Unauthorized.")
                return None
            
            if response.status_code != 200:
                print(f"\n Error {response.status_code} on year {year}")
                break

            data = response.json()
            results = data.get("results", [])
            
            if not results:
                break

            for movie in results:
                yearly_movies.append({
                    "tmdb_id": movie.get("id"),
                    "title": movie.get("title"),
                    "original_title": movie.get("original_title"),
                    "release_date": movie.get("release_date"),
                    "popularity": movie.get("popularity"),
                })

            # Check if we've reached the end or the TMDB 500-page limit
            if page >= data.get("total_pages", 1) or page >= 500:
                break
            
            page += 1
            time.sleep(0.1) # Rapid but safe

        except Exception as e:
            print(f"\n📡 Network glitch: {e}. Retrying...")
            time.sleep(2)
            continue
            
    return yearly_movies

# --- Main Execution ---
START_YEAR = 1950
END_YEAR = 1989
all_indian_movies = []

print(f"🚀 Fetching Indian movies from {START_YEAR} to {END_YEAR}...")

for year in tqdm(range(START_YEAR, END_YEAR + 1)):
    data = fetch_movies_by_year(year)
    if data is None: # Stop if token is invalid
        break
    all_indian_movies.extend(data)

# Save to CSV
if all_indian_movies:
    df = pd.DataFrame(all_indian_movies)
    df.drop_duplicates(subset=["tmdb_id"], inplace=True)
    df.to_csv("indian_movies_1950_1989.csv", index=False, encoding="utf-8-sig")
    print(f"\n✅ Success! Total movies saved: {len(df)}")
else:
    print("\n❌ No data was collected. Please check your token and connection.")