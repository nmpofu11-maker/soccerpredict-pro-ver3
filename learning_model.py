import json
import os
from datetime import datetime

class LearningModel:
    def __init__(self, filepath="model_weights.json", snapshot_dir="snapshots"):
        self.filepath = filepath
        self.snapshot_dir = snapshot_dir
        os.makedirs(snapshot_dir, exist_ok=True)
        self.weights = self._load_weights()
        self.settled_matches = self._load_settled_matches()

    def _load_weights(self):
        if os.path.exists(self.filepath):
            with open(self.filepath, 'r') as f:
                return json.load(f)
        return {
            "attack_weight": 1.0,
            "defense_weight": 1.0,
            "form_weight": 1.0,
            "home_advantage": 1.1,
            "learning_rate": 0.005,
            "total_predictions": 0,
            "correct_predictions": 0,
            "last_updated": None
        }

    def _load_settled_matches(self):
        filepath = "settled_matches.json"
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                return json.load(f)
        return []

    def _save_weights(self):
        self.weights["last_updated"] = datetime.now().isoformat()
        with open(self.filepath, 'w') as f:
            json.dump(self.weights, f, indent=2)
        self._create_snapshot()

    def _create_snapshot(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        snapshot_path = os.path.join(self.snapshot_dir, f"snapshot_{timestamp}.json")
        with open(snapshot_path, 'w') as f:
            json.dump(self.weights, f, indent=2)

    def rollback(self, snapshot_filename: str) -> bool:
        snapshot_path = os.path.join(self.snapshot_dir, snapshot_filename)
        if os.path.exists(snapshot_path):
            with open(snapshot_path, 'r') as f:
                self.weights = json.load(f)
            self._save_weights()
            return True
        return False

    def record_settlement(self, fixture_id: str, predicted_probs: dict, actual_outcome: str):
        # Prevent duplicate learning from the same match
        if any(m["fixture_id"] == fixture_id for m in self.settled_matches):
            return {"status": "error", "message": "Duplicate learning prevented."}

        # Measure accuracy
        self.weights["total_predictions"] += 1
        is_correct = False
        if actual_outcome == "home" and predicted_probs["home_win"] >= max(predicted_probs.values()):
            is_correct = True
        elif actual_outcome == "draw" and predicted_probs["draw"] >= max(predicted_probs.values()):
            is_correct = True
        elif actual_outcome == "away" and predicted_probs["away_win"] >= max(predicted_probs.values()):
            is_correct = True

        if is_correct:
            self.weights["correct_predictions"] += 1

        # Identify systematic errors and adjust mathematical weights (Online Gradient Descent step)
        # If the model was confident but wrong, penalize the weights slightly
        max_pred_prob = max(predicted_probs.values())
        if not is_correct and max_pred_prob > 50.0:
            error_margin = (max_pred_prob - 33.3) / 100.0
            self.weights["form_weight"] = max(0.5, self.weights["form_weight"] - (self.weights["learning_rate"] * error_margin))
            self.weights["home_advantage"] = max(0.8, self.weights["home_advantage"] - (self.weights["learning_rate"] * error_margin * 0.5))

        self.settled_matches.append({
            "fixture_id": fixture_id,
            "predicted_probs": predicted_probs,
            "actual_outcome": actual_outcome,
            "is_correct": is_correct,
            "timestamp": datetime.now().isoformat()
        })
        
        with open("settled_matches.json", 'w') as f:
            json.dump(self.settled_matches, f, indent=2)
            
        self._save_weights()
        return {"status": "success", "is_correct": is_correct, "accuracy": round((self.weights["correct_predictions"]/self.weights["total_predictions"])*100, 2)}