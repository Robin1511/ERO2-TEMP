"""
Export des résultats de simulation et d'analyse
"""

import os
import sys
import json
import pandas as pd
from typing import Dict, List, Any, Optional
from pathlib import Path

# Ajouter le répertoire racine au path pour importer config
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
import config


class DataExporter:
    """
    Classe pour exporter les résultats dans différents formats
    """
    
    def __init__(self, results_dir: str = None, reports_dir: str = None):
        """
        Initialise l'exporteur avec les répertoires de destination
        
        Args:
            results_dir: Répertoire pour les résultats bruts
            reports_dir: Répertoire pour les rapports
        """
        self.results_dir = Path(results_dir or config.RESULTS_DIR)
        self.reports_dir = Path(reports_dir or config.REPORTS_DIR)
        
        # Créer les répertoires s'ils n'existent pas
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
    
    def export_to_csv(self, data: Dict[str, Any], filename: str) -> str:
        """
        Exporte des données vers un fichier CSV
        
        Args:
            data: Dictionnaire ou DataFrame avec les données
            filename: Nom du fichier (sans extension)
        
        Returns:
            Chemin du fichier créé
        """
        filepath = self.results_dir / f"{filename}.csv"
        
        if isinstance(data, pd.DataFrame):
            df = data
        else:
            df = pd.DataFrame(data)
        
        df.to_csv(filepath, index=False)
        return str(filepath)
    
    def export_to_json(self, data: Dict[str, Any], filename: str) -> str:
        """
        Exporte des données vers un fichier JSON
        
        Args:
            data: Dictionnaire avec les données
            filename: Nom du fichier (sans extension)
        
        Returns:
            Chemin du fichier créé
        """
        filepath = self.results_dir / f"{filename}.json"
        
        # Convertir les arrays numpy en listes pour JSON
        def convert_to_serializable(obj):
            if isinstance(obj, (pd.Series, pd.DataFrame)):
                return obj.to_dict()
            if isinstance(obj, (list, tuple)):
                return [convert_to_serializable(item) for item in obj]
            if isinstance(obj, dict):
                return {k: convert_to_serializable(v) for k, v in obj.items()}
            if hasattr(obj, 'tolist'):  # numpy array
                return obj.tolist()
            return obj
        
        serializable_data = convert_to_serializable(data)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(serializable_data, f, indent=2, ensure_ascii=False)
        
        return str(filepath)
    
    def export_metrics(self, metrics: Dict[str, Any], scenario_name: str) -> Dict[str, str]:
        """
        Exporte les métriques d'un scénario dans plusieurs formats
        
        Args:
            metrics: Dictionnaire contenant les métriques
            scenario_name: Nom du scénario
        
        Returns:
            Dictionnaire avec les chemins des fichiers créés
        """
        files = {}
        
        # Export CSV
        files['csv'] = self.export_to_csv(metrics, f"{scenario_name}_metrics")
        
        # Export JSON
        files['json'] = self.export_to_json(metrics, f"{scenario_name}_metrics")
        
        return files
    
    def export_benchmark_results(self, 
                                 results: List[Dict[str, Any]], 
                                 scenario_name: str) -> str:
        """
        Exporte les résultats de benchmarking
        
        Args:
            results: Liste de dictionnaires avec les résultats de chaque run
            scenario_name: Nom du scénario
        
        Returns:
            Chemin du fichier créé
        """
        df = pd.DataFrame(results)
        return self.export_to_csv(df, f"{scenario_name}_benchmark")

