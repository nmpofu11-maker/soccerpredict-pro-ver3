# SoccerPredict Pro

A complete, fully functional football prediction application built with pure mathematical online learning and local server-side JSON persistence.

## Features
- **Real-World Data**: Integrates with SportAPI.ai (primary) and ESPN scraping (additional).
- **Mathematical Prediction Engine**: Calculates 1X2 probabilities using a Poisson-based model adjusted by team intelligence.
- **Strict Evidence Rules**: Enforces 13 core prediction rules. Matches without sufficient qualifying data explicitly return **INSUFFICIENT VERIFIED DATA**.
- **My 80 Favourite Teams**: Dedicated dashboard with automatic fixture highlighting for a curated list of real-world teams across 40+ countries.
- **Online Learning Model**: Continuously learns from settled matches, adjusts mathematical weights, prevents duplicate learning, and supports historical snapshot rollbacks.
- **Accumulator Builder**: Validates selections against evidence rules before allowing accumulator construction.

## Setup & Installation

1. Clone the repository:
   \\\ash
   git clone https://github.com/YOUR_USERNAME/soccerpredict-pro.git
   cd soccerpredict-pro
   \\\

2. Create and activate a virtual environment:
   \\\ash
   python -m venv venv
   # Windows
   .\venv\Scripts\Activate.ps1
   # macOS/Linux
   source venv/bin/activate
   \\\

3. Install dependencies:
   \\\ash
   pip install fastapi uvicorn requests beautifulsoup4 pydantic
   \\\

4. Set your SportAPI.ai key (optional but recommended for live data):
   \\\ash
   # Windows PowerShell
   $env:SPORTAPI_AI_KEY="your_actual_api_key_here"
   \\\

5. Run the application:
   \\\ash
   python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   \\\

6. Access the interactive API dashboard at: http://localhost:8000/docs

## Operational Controls
The application includes owner-controlled endpoints for:
- Automatic/Manual data ingestion
- Prediction generation and freezing
- Automatic settlement and learning updates
- Fixture refreshes

## Disclaimer
Model probabilities are mathematical estimates based on historical and current statistical evidence, not guarantees. This application is designed for analytical and informational purposes.
