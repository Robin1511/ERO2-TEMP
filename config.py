"""
Configuration globale pour le projet ERO2 - Systèmes d'attente
"""

# Paramètres de simulation
SIMULATION_TIME = 10000  # Temps total de simulation
WARMUP_TIME = 1000      # Période de warm-up pour atteindre le régime stationnaire
NUM_RUNS = 100          # Nombre de runs pour le benchmarking statistique
CONFIDENCE_LEVEL = 0.95  # Niveau de confiance pour les intervalles

# Seeds pour reproductibilité
RANDOM_SEED = 42

# Paramètres par défaut pour les modèles
DEFAULT_LAMBDA = 0.5    # Taux d'arrivée (clients/unité de temps)
DEFAULT_MU = 1.0        # Taux de service (clients/unité de temps)
DEFAULT_C = 1           # Nombre de serveurs

# Paramètres d'export
RESULTS_DIR = "results"
REPORTS_DIR = "reports"
EXPORT_FORMAT = "csv"   # Format d'export des résultats bruts

# Paramètres de visualisation
FIGURE_SIZE = (12, 8)
DPI = 100
FIGURE_FORMAT = "png"

