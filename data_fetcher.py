import requests
from bs4 import BeautifulSoup
from datetime import datetime
from config import SPORTAPI_AI_KEY, SPORTAPI_AI_BASE_URL

class DataFetcher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {SPORTAPI_AI_KEY}"})

    def fetch_sportapi_fixtures(self, date_str: str):
        """Fetches real fixtures from SportAPI.ai"""
        try:
            # Example endpoint; adjust to actual SportAPI.ai documentation
            response = self.session.get(f"{SPORTAPI_AI_BASE_URL}/fixtures?date={date_str}")
            response.raise_for_status()
            data = response.json()
            
            # Enforce Rule 5: Provider information must retain its origin
            for fixture in data.get("fixtures", []):
                fixture["data_source"] = "SportAPI.ai"
                fixture["corroboration_status"] = "single_source"
            return data.get("fixtures", [])
        except Exception as e:
            print(f"SportAPI.ai fetch failed: {e}")
            return []

    def scrape_espn_fixtures(self, date_str: str):
        """Scrapes additional football information from ESPN"""
        try:
            url = f"https://www.espn.com/soccer/scoreboard/_/date/{date_str}"
            response = self.session.get(url, headers={"User-Agent": "Mozilla/5.0"})
            soup = BeautifulSoup(response.text, 'html.parser')
            
            espn_fixtures = []
            # Note: ESPN DOM structure may require periodic selector updates
            for match in soup.find_all("div", class_="ScoreCell__Match"): # Simplified selector
                home_team = match.find("div", class_="TeamName").text.strip()
                away_team = match.find("div", class_="TeamName").text.strip() # Adjust for actual away selector
                score = match.find("div", class_="ScoreCell__Score").text.strip()
                
                espn_fixtures.append({
                    "home_team": home_team,
                    "away_team": away_team,
                    "score": score if score != "-" else None,
                    "data_source": "ESPN_Scraped",
                    "corroboration_status": "single_source",
                    "scrape_timestamp": datetime.now().isoformat()
                })
            return espn_fixtures
        except Exception as e:
            print(f"ESPN scrape failed: {e}")
            return []

    def cross_reference_fixtures(self, sportapi_data, espn_data):
        """Enforces Rule 6 & 7: Single-source not represented as corroborated; conflicts flagged."""
        merged = []
        for sp_fixture in sportapi_data:
            sp_fixture["corroboration_status"] = "single_source"
            sp_fixture["conflict_detected"] = False
            
            # Simple matching logic (in production, use official fixture IDs)
            espn_match = next((e for e in espn_data if e["home_team"] in sp_fixture["home_team"] and e["away_team"] in sp_fixture["away_team"]), None)
            
            if espn_match:
                sp_fixture["corroboration_status"] = "corroborated"
                if espn_match.get("score") and sp_fixture.get("score") and espn_match["score"] != sp_fixture["score"]:
                    sp_fixture["conflict_detected"] = True # Enforces Rule 7
            
            merged.append(sp_fixture)
        return merged