# Projet ERO2 - Analyse de Systèmes d'Attente

Ce projet implémente une analyse complète de systèmes d'attente, combinant modèles théoriques et simulation événementielle.

## Structure du projet

```
ERO2/
├── README.md                    # Ce fichier
├── requirements.txt             # Dépendances Python
├── config.py                   # Configuration globale
├── src/
│   ├── models/                 # Modèles théoriques (M/M/1, M/M/c, M/G/1)
│   ├── simulation/             # Simulation événementielle avec SimPy
│   ├── analysis/               # Calcul de métriques et analyse
│   ├── visualization/          # Génération de graphiques et rapports
│   └── utils/                  # Utilitaires (distributions, export)
├── scenarios/                  # Scénarios d'étude
│   ├── scenario1_basic.py     # Scénario 1 : M/M/1
│   ├── scenario2_complex.py   # Scénario 2 : M/M/c
│   ├── scenario3_network.py   # Scénario 3 : M/G/1
│   └── scenario4_practical.py # Scénario 4 : Application pratique
├── results/                    # Résultats bruts (générés)
├── reports/                    # Rapports d'analyse (générés)
└── notebooks/                  # Notebooks Jupyter pour exploration
```

## Installation

1. Installer les dépendances :
```bash
pip install -r requirements.txt
```

2. Les répertoires `results/` et `reports/` seront créés automatiquement lors de l'exécution.

## Utilisation

### Exécuter un scénario

Pour exécuter un scénario spécifique :

```bash
python scenarios/scenario1_basic.py
python scenarios/scenario2_complex.py
python scenarios/scenario3_network.py
python scenarios/scenario4_practical.py
```

### Utiliser le notebook Jupyter

```bash
jupyter notebook notebooks/exploration.ipynb
```

## Fonctionnalités

### Modèles théoriques

- **M/M/1** : File d'attente simple avec un serveur
- **M/M/c** : Système multi-serveurs
- **M/G/1** : Service avec distribution générale

Chaque modèle calcule :
- Temps de séjour moyen (W)
- Nombre moyen de clients dans le système (L)
- Taux d'utilisation (ρ)
- Probabilité de blocage
- Conditions de stabilité

### Simulation

- Simulation événementielle avec SimPy
- Support de différentes distributions de service
- Systèmes multi-serveurs
- Collecte de statistiques détaillées

### Analyse

- Calcul de métriques de performance
- Analyse de stabilité et convergence
- Benchmarking statistique avec intervalles de confiance
- Comparaison théorie vs simulation

### Visualisation

- Graphiques d'évolution temporelle
- Distributions des temps d'attente
- Comparaisons théorie/simulation
- Analyses de sensibilité
- Génération de rapports PDF et HTML

## Scénarios d'étude

### Scénario 1 : Système M/M/1
Analyse théorique complète avec validation par simulation. Étude de la stabilité et recommandations.

### Scénario 2 : Système M/M/c
Impact du nombre de serveurs, optimisation et analyse coût-performance.

### Scénario 3 : Système M/G/1
Analyse de l'impact de différentes distributions de service et comportements pathologiques.

### Scénario 4 : Application pratique
Modélisation d'un centre d'appels avec analyse des risques UX et recommandations opérationnelles.

## Configuration

Les paramètres globaux peuvent être modifiés dans `config.py` :
- `SIMULATION_TIME` : Temps total de simulation
- `WARMUP_TIME` : Période de warm-up
- `NUM_RUNS` : Nombre de runs pour le benchmarking
- `CONFIDENCE_LEVEL` : Niveau de confiance pour les intervalles

## Résultats

Les résultats sont exportés dans :
- `results/` : Données brutes en CSV et JSON
- `reports/` : Rapports PDF et HTML avec graphiques

## Auteurs

Projet réalisé dans le cadre du cours ERO2 - Évaluation en situation.

## Licence

Ce projet est réalisé à des fins éducatives.

