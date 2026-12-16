
DEPRESSION = {
    "DepressedMood",
    "Anhedonia",
    "AppetiteDecrease",
    "AppetiteIncrease",
    "DifficultyConcentrating",
    "DiminishedAbilityToThink",
    "ExcessiveGuilt",
    "Fatigue",
    "FeelingsOfWorthlessness",
    "Hypersomnia",
    "Insomnia",
    "IrritableMood",
    "LossOfEnergy",
    "PsychomotorAgitation",
    "PsychomotorRetardation",
    "RecurrentThoughtsOfDeath",
    "SleepDisturbance",
    "SuicidalIdeation",
    "WeightGain",
    "WeightLoss"
}

ANXIETY = {
    "ExcessiveAnxiety",
    "FeelingOnEdge",
    "MindGoingBlank",
    "MuscleTension",
    "Restlessness",
    "UncontrollableWorry"
}

MANIA = {
    "Distractability",
    "ElevatedMood",
    "FlightOfIdeas",
    "Grandiosity",
    "IncreasedEnergy",
    "IncreasedGoalDirectedActivity",
    "InflatedSelfEsteem",
    "MoreTalkativeThanUsual",
    "PressureToKeepTalking",
    "PsychomotorAgitation",
    "RacingThoughts",
    "RiskyBehavior"
}

KNOWN_SYMPTOMS = DEPRESSION | ANXIETY | MANIA


# Shared classification criteria

CLASSIFICATION_CRITERIA = {
    "MajorDepressionDisorder": {
        "depression": {
            "minimum": 5,
            "core_any": ["DepressedMood", "Anhedonia"]
        }
    },
    "AnxietyDisorder": {
        "anxiety": {
            "minimum": 3,
            "core_any": ["ExcessiveAnxiety", "UncontrollableWorry"]
        }
    },
    "ManicDisorder": {
        "mania": {
            "minimum": 3,
            "core_any": ["ElevatedMood", "IncreasedEnergy"]
        }
    },
    "BipolarDisorder": {
        "depression": {
            "minimum": 3,
            "core_any": ["DepressedMood", "Anhedonia"]
        },
        "mania": {
            "minimum": 2,
            "core_any": ["ElevatedMood", "IncreasedEnergy"]
        }
    }
}
