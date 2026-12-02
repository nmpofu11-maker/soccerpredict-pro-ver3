import os

# SPORTAPI.AI CONFIGURATION
# Replace with your actual API key. The application will fail gracefully if missing.
SPORTAPI_AI_KEY = os.getenv("SPORTAPI_AI_KEY", "YOUR_SPORTAPI_AI_KEY_HERE")
SPORTAPI_AI_BASE_URL = "https://api.sportapi.ai/v1"

# FAVOURITE TEAMS (Exact list provided, no inventions)
FAVORITE_TEAMS = {
    "Albania": {"Kategoria Superiore": ["FC Dinamo City", "KF Laçi"]},
    "Algeria": {"Ligue Professionnelle 1": ["MC Oran"]},
    "Armenia": {"Armenian Premier League": ["FC Noah", "FC Pyunik"]},
    "Austria": {"Regionalliga Mitte": ["Wolfsberger AC Amateure"]},
    "Belarus": {"Belarusian Premier League": ["Dnepr Mogilev", "FC Gomel"]},
    "Belgium": {"Belgian Pro League": ["Club Brugge", "RC Sporting Charleroi"]},
    "Bolivia": {"División Profesional": ["Bolívar"]},
    "China": {"Chinese Super League": ["Beijing Guoan", "Qingdao Hainiu", "Shanghai Port", "Shanghai Shenhua"]},
    "Colombia": {"Categoría Primera B": ["Real Cartagena"], "Liga Femenina": ["Atlético Nacional Medellín Women"]},
    "Croatia": {"HNL": ["Dinamo Zagreb", "Rijeka"], "1. HNLŽ": ["ŽNK Agram Women"]},
    "Denmark": {"Danmarksserien": ["Vorup FB"]},
    "Estonia": {"Meistriliiga": ["FC Flora Tallinn", "FC Nõmme United"], "Esiliiga": ["Viimsi JK"]},
    "Finland": {"Veikkausliiga": ["Gnistan Helsinki"], "Ykkösliiga": ["Ekenäs IF Fotboll"]},
    "France": {"Ligue 1": ["FC Nantes"], "International Youth": ["France U16"]},
    "Georgia": {"Erovnuli Liga": ["FC Iberia 1999 Tbilisi"]},
    "Iceland": {"Besta deild karla": ["Fram Reykjavík"]},
    "India": {"Indian Super League": ["Mohun Bagan Super Giant"]},
    "Indonesia": {"Liga 1": ["Madura United"]},
    "Ireland": {"League of Ireland Premier Division": ["St. Patrick's Athletic"], "Women's Premier Division": ["Shelbourne Women", "Sligo Rovers Women"]},
    "Italy": {"Serie A": ["Napoli"], "Serie C Group A": ["US Pergolettese"], "Serie A Women": ["Inter Milan Women"]},
    "Japan": {"International Youth": ["Japan U16"]},
    "Latvia": {"Virslīga": ["Riga FC", "Rīgas Futbola Skola (RFS)"], "1. līga": ["Saldus SS/Leevon"]},
    "Lithuania": {"I Lyga": ["BE1 NFA"]},
    "Malaysia": {"Malaysia Super League": ["Johor Darul Ta'zim FC"]},
    "Mongolia": {"Mongolian Premier League": ["FC Ulaanbaatar", "Hunters FC"]},
    "Montenegro": {"Montenegrin First League": ["FK Mladost DG"]},
    "Netherlands": {"Eredivisie": ["NEC Nijmegen"]},
    "Northern Ireland": {"Women's Premiership": ["Linfield Women"]},
    "Norway": {"3. divisjon": ["Haugesund B", "Lillestrøm B"], "Toppserien": ["Rosenborg BK Women"], "Nasjonal U19": ["Bærum U19", "Lørenskog U19"]},
    "Peru": {"International Women": ["Peru Women"]},
    "Poland": {"International Women": ["Poland Women"]},
    "Portugal": {"Campeonato Nacional Juniores U19": ["Benfica U19"]},
    "Romania": {"SuperLiga": ["Fotbal Club FCSB"]},
    "Russia": {"Youth Football League": ["Almaz-Antey Youth", "FK Rostov Youth"]},
    "Scotland": {"Scottish Championship": ["St Johnstone F.C."]},
    "Slovakia": {"Niké liga": ["MŠK Žilina"]},
    "Slovenia": {"2. SNL": ["Slovan Ljubljana", "Tabor Sežana"]},
    "Sweden": {"Ettan": ["BK Forward", "Qviding FIF", "Tvååkers IF"], "Division 2": ["Ahlafors IF", "Smedby AIS", "Stenungsunds IF", "Täfteå IK"]},
    "Tanzania": {"Tanzanian Premier League": ["Azam", "Tabora United FC"]},
    "Thailand": {"Thai League 3 Southern": ["Pattani"]},
    "Uruguay": {"International": ["Uruguay"], "Tercera División": ["Boston River Reserve", "Peñarol Reserve"], "Campeonato Uruguayo Femenino": ["Nacional de Football Women"]},
    "Vietnam": {"V.League 2": ["PVF-CAND FC", "Trường Tươi Đồng Nai"]}
}

# Flatten favorite teams for quick lookup
FLAT_FAVORITE_TEAMS = set()
for country, leagues in FAVORITE_TEAMS.items():
    for league, teams in leagues.items():
        for team in teams:
            FLAT_FAVORITE_TEAMS.add(team.lower())

MIN_MATCHES_FOR_EVIDENCE = 5