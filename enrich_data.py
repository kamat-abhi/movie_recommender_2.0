import os
import pandas as pd
import requests
from tqdm import tqdm
import time
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

load_dotenv()

# --- CONFIGURATION ---
API_TOKEN = os.getenv("TMDB_API_KEY")
INPUT_FILE = "indian_movies_1950_1989.csv"
OUTPUT_FILE = "indian_movies_1950_1989_enriched.csv"
MAX_WORKERS = 10  # Reduced to 10 for better stability during high-volume retries

# 1. Setup a "Smart Session" that knows how to retry automatically
session = requests.Session()
retry_strategy = Retry(
    total=10,                # Try each movie up to 10 times if it fails
    backoff_factor=2,        # Wait longer each time (2s, 4s, 8s...)
    status_forcelist=[429, 500, 502, 503, 504], # Retry on these specific errors
)
adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("https://", adapter)
session.headers.update({
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json;charset=utf-8"
})

def get_movie_full_details(movie):
    """Fetches details. Never skips. Retries until success or max attempts reached."""
    movie_id = movie['tmdb_id']
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?append_to_response=credits"
    
    try:
        # The 'retry_strategy' handles the loop for us now
        response = session.get(url, timeout=20)
        
        if response.status_code == 200:
            data = response.json()
            
            # Extract
            crew = data.get('credits', {}).get('crew', [])
            cast = data.get('credits', {}).get('cast', [])
            
            movie.update({
                "overview": data.get("overview"),
                "genres": ", ".join([g['name'] for g in data.get('genres', [])]),
                "director": ", ".join([m['name'] for m in crew if m['job'] == 'Director']),
                "cast": ", ".join([a['name'] for a in cast[:5]]),
                "status": "Success"
            })
            return movie
    except Exception as e:
        # This only triggers if even 10 retries failed
        movie["status"] = f"Failed after retries: {str(e)}"
    
    return movie

# --- Execution ---

if __name__ == "__main__":
    if not os.path.exists(INPUT_FILE):
        print(f"❌ Error: {INPUT_FILE} not found. Run your list-fetcher script first!")
    else:
        df = pd.read_csv(INPUT_FILE)
        movie_list = df.to_dict('records')
        enriched_data = []

        print(f"🚀 Enrichment starting. I will NOT skip any movies.")
        
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            # Send all movies to the workers
            futures = [executor.submit(get_movie_full_details, m) for m in movie_list]
            
            # Progress bar updates as each movie finishes its retries
            for future in tqdm(as_completed(futures), total=len(movie_list), desc="Enriching"):
                enriched_data.append(future.result())

        # Save to final CSV
        final_df = pd.DataFrame(enriched_data)
        final_df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
        
        # Check if any actually failed
        fail_count = len(final_df[final_df['status'].str.contains("Failed", na=False)])
        if fail_count > 0:
            print(f"\n⚠️ Finished, but {fail_count} movies could not be reached after 10 tries each.")
        else:
            print(f"\n✅ Perfect! All {len(final_df)} movies enriched and saved.")