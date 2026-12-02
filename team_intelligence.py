class TeamIntelligence:
    def __init__(self):
        self.profiles = {}

    def update_profile(self, team_name: str, match_data: list):
        """Calculates offensive/defensive strength, form, and consistency."""
        if len(match_data) < 5:
            return None # Insufficient data

        goals_scored = [m["goals_for"] for m in match_data]
        goals_conceded = [m["goals_against"] for m in match_data]
        
        avg_scored = sum(goals_scored) / len(goals_scored)
        avg_conceded = sum(goals_conceded) / len(goals_conceded)
        
        # Recent form (last 5 matches: W=3, D=1, L=0)
        form_points = 0
        for m in match_data[-5:]:
            if m["result"] == "W": form_points += 3
            elif m["result"] == "D": form_points += 1

        self.profiles[team_name] = {
            "team_name": team_name,
            "matches_played": len(match_data),
            "offensive_strength": avg_scored / 1.5, # Normalized against league avg ~1.5
            "defensive_strength": avg_conceded / 1.5,
            "recent_form_points": form_points,
            "goals_scored_total": sum(goals_scored),
            "goals_conceded_total": sum(goals_conceded),
            "last_updated": match_data[-1]["date"]
        }
        return self.profiles[team_name]

    def get_profile(self, team_name: str):
        return self.profiles.get(team_name.lower(), None)