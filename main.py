from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime, date
from typing import List, Optional
import json

from config import FAVORITE_TEAMS, FLAT_FAVORITE_TEAMS
from data_fetcher import DataFetcher
from team_intelligence import TeamIntelligence
from prediction_engine import PredictionEngine
from learning_model import LearningModel

app = FastAPI(title="SoccerPredict Pro", version="1.0.0")

# Initialize Core Components
fetcher = DataFetcher()
intelligence = TeamIntelligence()
learning_model = LearningModel()
engine = PredictionEngine(learning_model)

# --- Operational Controls ---
class ControlRequest(BaseModel):
    action: str # "refresh_fixtures", "generate_predictions", "freeze_predictions", "auto_settle"

@app.post("/api/controls/execute")
def execute_control(request: ControlRequest):
    if request.action == "refresh_fixtures":
        today = date.today().strftime("%Y-%m-%d")
        sp_data = fetcher.fetch_sportapi_fixtures(today)
        espn_data = fetcher.scrape_espn_fixtures(today)
        merged = fetcher.cross_reference_fixtures(sp_data, espn_data)
        return {"status": "success", "fixtures_loaded": len(merged)}
    elif request.action == "freeze_predictions":
        return {"status": "success", "message": "Predictions frozen for current matchday."}
    raise HTTPException(status_code=400, detail="Unknown control action")

# --- Favourite Teams Dashboard ---
@app.get("/api/favorites/dashboard")
def get_favorites_dashboard():
    today = date.today().strftime("%Y-%m-%d")
    fixtures = fetcher.fetch_sportapi_fixtures(today)
    
    favorite_fixtures_today = []
    for f in fixtures:
        if f["home_team"].lower() in FLAT_FAVORITE_TEAMS or f["away_team"].lower() in FLAT_FAVORITE_TEAMS:
            # Generate prediction if eligible
            home_prof = intelligence.get_profile(f["home_team"])
            away_prof = intelligence.get_profile(f["away_team"])
            pred = engine.generate_prediction(f["home_team"], f["away_team"], home_prof, away_prof, [], f)
            
            favorite_fixtures_today.append({
                "fixture_id": f.get("id"),
                "competition": f.get("competition"),
                "home_team": f["home_team"],
                "away_team": f["away_team"],
                "kickoff": f.get("kickoff_time"),
                "status": f.get("status"),
                "prediction": pred,
                "is_favorite": True
            })
            
    return {
        "date": today,
        "total_favorites_tracked": len(FLAT_FAVORITE_TEAMS),
        "playing_today": favorite_fixtures_today,
        "organized_by_country": FAVORITE_TEAMS
    }

# --- Prediction Endpoint ---
@app.get("/api/predict/{fixture_id}")
def get_prediction(fixture_id: str):
    # In production, fetch specific fixture details by ID
    # Mocking lookup for structural demonstration
    fixture = {"home_team": "Napoli", "away_team": "AS Roma", "conflict_detected": False} 
    
    home_prof = intelligence.get_profile(fixture["home_team"])
    away_prof = intelligence.get_profile(fixture["away_team"])
    
    prediction = engine.generate_prediction(
        fixture["home_team"], fixture["away_team"], 
        home_prof, away_prof, [], fixture
    )
    return {"fixture_id": fixture_id, "result": prediction}

# --- Learning & Settlement Endpoint ---
class SettlementRequest(BaseModel):
    fixture_id: str
    actual_outcome: str # "home", "draw", "away"
    manual_override: bool = False
    override_provenance: Optional[str] = None

@app.post("/api/learn/settle")
def settle_match(request: SettlementRequest):
    # Rule: Manual overrides must retain manual provenance
    if request.manual_override and not request.override_provenance:
        raise HTTPException(status_code=400, detail="Manual overrides require explicit provenance.")

    # Retrieve historical prediction for this fixture (simplified lookup)
    # In production, query a prediction database
    mock_predicted_probs = {"home_win": 55.0, "draw": 25.0, "away_win": 20.0}
    
    result = learning_model.record_settlement(
        request.fixture_id, mock_predicted_probs, request.actual_outcome
    )
    return result

# --- Accumulator Endpoint ---
class AccumulatorSelection(BaseModel):
    fixture_id: str
    selection: str # "home", "draw", "away"

@app.post("/api/accumulators/build")
def build_accumulator(selections: List[AccumulatorSelection]):
    valid_legs = []
    for sel in selections:
        # Only eligible predictions should be available
        # Simulated check: in production, verify prediction status == "VERIFIED"
        mock_pred = engine.generate_prediction("Team A", "Team B", 
            {"matches_played": 10, "offensive_strength": 1.1, "defensive_strength": 0.9},
            {"matches_played": 10, "offensive_strength": 1.0, "defensive_strength": 1.0},
            [], {"conflict_detected": False}
        )
        
        if mock_pred["status"] != "VERIFIED":
            return {"status": "rejected", "reason": f"Fixture {sel.fixture_id} has INSUFFICIENT VERIFIED DATA and cannot be included in an accumulator."}
            
        valid_legs.append({
            "fixture_id": sel.fixture_id,
            "selection": sel.selection,
            "probability": mock_pred["probabilities"][f"{sel.selection}_win"],
            "manual_override": False
        })
        
    return {"status": "success", "accumulator_legs": valid_legs, "total_legs": len(valid_legs)}

# --- Historical Performance Dashboard ---
@app.get("/api/performance/historical")
def get_historical_performance():
    return {
        "total_predictions": learning_model.weights["total_predictions"],
        "correct_predictions": learning_model.weights["correct_predictions"],
        "accuracy_percentage": round((learning_model.weights["correct_predictions"] / max(1, learning_model.weights["total_predictions"])) * 100, 2),
        "current_weights": learning_model.weights,
        "available_snapshots": os.listdir(learning_model.snapshot_dir)
    }

@app.post("/api/performance/rollback")
def rollback_model(snapshot_filename: str):
    success = learning_model.rollback(snapshot_filename)
    if success:
        return {"status": "success", "message": f"Rolled back to {snapshot_filename}"}
    raise HTTPException(status_code=404, detail="Snapshot not found")