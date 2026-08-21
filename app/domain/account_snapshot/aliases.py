DRIVER_ALIASES = {
    "name": ("driName", "name", "driverName", "driver_name"),
    "concentration": ("concentration", "concentracao"),
    "talent": ("talent", "talento"),
    "aggressiveness": ("aggressiveness", "aggression", "agressividade"),
    "experience": ("experience", "experiencia"),
    "technical_insight": (
        "techInsight",
        "technicalInsight",
        "technical_insight",
        "technicalKnowledge",
        "technical_knowledge",
        "conhecimentoTecnico",
    ),
    "stamina": ("stamina", "resistance", "resistencia"),
    "charisma": ("charisma", "carisma"),
    "motivation": ("motivation", "motivacao"),
    "weight_kg": ("weight", "weightKg", "weight_kg", "peso"),
}

RACE_ALIASES = {
    "season": ("season", "seasonNumber", "season_number", "selSeasonNb", "temporada"),
    "race_number": ("race", "raceNumber", "race_number", "selRaceNb", "round", "corrida"),
    "track_api_name": ("trackName", "track", "track_name", "circuit", "pista"),
    "track_id": ("trackId", "track_id", "circuitId", "circuit_id"),
}

FLAT_CAR_PARTS = {
    "chassis": ("Chassis", "lvlChassis", "usaChassis"),
    "engine": ("Engine", "lvlEngine", "usaEngine"),
    "front_wing": ("FWing", "lvlFWing", "usaFWing"),
    "rear_wing": ("RWing", "lvlRWing", "usaRWing"),
    "underbody": ("Underbody", "lvlUnderbody", "usaUnderbody"),
    "sidepods": ("Sidepods", "lvlSidepods", "usaSidepods"),
    "cooling": ("Cooling", "lvlCooling", "usaCooling"),
    "gearbox": ("Gear", "lvlGear", "usaGear"),
    "brakes": ("Brakes", "lvlBrakes", "usaBrakes"),
    "suspension": ("Susp", "lvlSusp", "usaSusp"),
    "electronics": ("Electronics", "lvlElectronics", "usaElectronics"),
}

PART_NAME_ALIASES = {
    "chassis": "chassis", "chassi": "chassis",
    "engine": "engine", "motor": "engine",
    "front_wing": "front_wing", "frontwing": "front_wing", "fwing": "front_wing", "asa_dianteira": "front_wing",
    "rear_wing": "rear_wing", "rearwing": "rear_wing", "rwing": "rear_wing", "asa_traseira": "rear_wing",
    "underbody": "underbody", "floor": "underbody", "assoalho": "underbody",
    "sidepods": "sidepods", "side_pods": "sidepods", "laterais": "sidepods",
    "cooling": "cooling", "radiator": "cooling", "radiador": "cooling",
    "gearbox": "gearbox", "gear": "gearbox", "cambio": "gearbox",
    "brakes": "brakes", "freios": "brakes",
    "suspension": "suspension", "susp": "suspension", "suspensao": "suspension",
    "electronics": "electronics", "eletronicos": "electronics",
}

EXPECTED_PARTS = tuple(FLAT_CAR_PARTS)
