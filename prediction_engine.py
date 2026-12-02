import math
from config import MIN_MATCHES_FOR_EVIDENCE

class PredictionEngine:
    def __init__(self, learning_model):
        self.learning_model = learning_model

    def _poisson_prob(self, lam: float, k: int) -> float:
        return (math.exp(-lam) * (lam ** k)) / math.factorial(k)

    def generate_prediction(self, home_team: str, away_team: str, home_profile: dict, away_profile: dict, h2h_data: list, fixture_info: dict):
        # Rule 1, 2, 11, 12: Evidence before predictions. Insufficient data = rejection.
        if not home_profile or home_profile["matches_played"] < MIN_MATCHES_FOR_EVIDENCE:
            return {"status": "INSUFFICIENT VERIFIED DATA", "reason": f"Home team {home_team} lacks qualifying evidence (< {MIN_MATCHES_FOR_EVIDENCE} matches)."}
        if not away_profile or away_profile["matches_played"] < MIN_MATCHES_FOR_EVIDENCE:
            return {"status": "INSUFFICIENT VERIFIED DATA", "reason": f"Away team {away_team} lacks qualifying evidence (< {MIN_MATCHES_FOR_EVIDENCE} matches)."}
        
        # Rule 7: Conflicting fixture information must not be silently ignored.
        if fixture_info.get("conflict_detected"):
            return {"status": "INSUFFICIENT VERIFIED DATA", "reason": "Conflicting fixture information detected between data sources."}

        # Rule 10: Missing statistics must never be fabricated. (Profiles are None if missing, caught above)

        # Mathematical Model: Independent Poisson (adjusted by learned weights)
        w = self.learning_model.weights
        league_avg_goals = 1.5 # In production, fetch dynamically from league standings
        
        home_exp_goals = (home_profile["offensive_strength"] * away_profile["defensive_strength"] * league_avg_goals) * w["home_advantage"] * w["attack_weight"]
        away_exp_goals = (away_profile["offensive_strength"] * home_profile["defensive_strength"] * league_avg_goals) * w["defense_weight"]

        prob_home, prob_draw, prob_away = 0.0, 0.0, 0.0

        # Calculate scoreline probabilities up to 5-5
        for i in range(6):
            for j in range(6):
                prob = self._poisson_prob(home_exp_goals, i) * self._poisson_prob(away_exp_goals, j)
                if i > j:
                    prob_home += prob
                elif i == j:
                    prob_draw += prob
                else:
                    prob_away += prob

        # Normalize to exactly 100%
        total = prob_home + prob_draw + prob_away
        p_home = round((prob_home / total) * 100, 2)
        p_draw = round((prob_draw / total) * 100, 2)
        p_away = round((prob_away / total) * 100, 2)

        # Determine confidence based on probability spread
        max_prob = max(p_home, p_draw, p_away)
        confidence = "High" if max_prob > 60 else "Medium" if max_prob > 45 else "Low"

        return {
            "status": "VERIFIED",
            "probabilities": {"home_win": p_home, "draw": p_draw, "away_win": p_away},
            "expected_goals": {"home": round(home_exp_goals, 2), "away": round(away_exp_goals, 2)},
            "confidence": confidence,
            "disclaimer": "Model probabilities are estimates, not guarantees. (Rule 13)"
        }