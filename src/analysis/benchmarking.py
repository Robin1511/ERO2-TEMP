"""
Benchmarking statistique et comparaison théorie vs simulation
"""

import sys
import numpy as np
from typing import Dict, List, Any, Callable, Optional
from scipy import stats
from pathlib import Path

# Ajouter le répertoire racine au path pour importer config
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
import config

from ..simulation import QueueSimulator
from .metrics import MetricsCalculator


class BenchmarkRunner:
    """
    Exécute des benchmarks statistiques avec plusieurs runs
    """
    
    def __init__(self,
                 simulator_factory: Callable[[], QueueSimulator],
                 theory_model: Any = None):
        """
        Initialise le benchmark runner
        
        Args:
            simulator_factory: Fonction qui crée une instance de simulateur
            theory_model: Modèle théorique pour comparaison (optionnel)
        """
        self.simulator_factory = simulator_factory
        self.theory_model = theory_model
    
    def run_multiple_simulations(self,
                                num_runs: int = None,
                                simulation_time: float = None,
                                warmup_time: float = None,
                                seeds: Optional[List[int]] = None) -> List[Dict[str, Any]]:
        """
        Exécute plusieurs simulations avec différents seeds
        
        Args:
            num_runs: Nombre de runs à exécuter
            simulation_time: Temps de simulation par run
            warmup_time: Temps de warm-up
            seeds: Liste de seeds (générés automatiquement si None)
        
        Returns:
            Liste de résultats de simulation
        """
        num_runs = num_runs or config.NUM_RUNS
        simulation_time = simulation_time or config.SIMULATION_TIME
        warmup_time = warmup_time or config.WARMUP_TIME
        
        if seeds is None:
            seeds = list(range(num_runs))
        
        results = []
        
        for i, seed in enumerate(seeds[:num_runs]):
            simulator = self.simulator_factory()
            simulator.seed = seed
            
            result = simulator.run(simulation_time=simulation_time, warmup_time=warmup_time)
            result['run_id'] = i
            result['seed'] = seed
            
            results.append(result)
        
        return results
    
    def calculate_statistics(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calcule les statistiques agrégées sur plusieurs runs
        
        Args:
            results: Liste de résultats de simulation
        
        Returns:
            Dictionnaire avec les statistiques agrégées
        """
        # Calculer les métriques pour chaque run
        all_metrics = []
        for result in results:
            metrics = MetricsCalculator.calculate_all_metrics(result)
            all_metrics.append(metrics)
        
        # Agréger les métriques
        aggregated = {}
        
        # Pour chaque métrique, calculer moyenne, écart-type, min, max
        metric_names = set()
        for metrics in all_metrics:
            metric_names.update(metrics.keys())
        
        for metric_name in metric_names:
            values = [m.get(metric_name, 0) for m in all_metrics]
            values = [v for v in values if not (np.isnan(v) or np.isinf(v))]
            
            if values:
                aggregated[f'{metric_name}_mean'] = np.mean(values)
                aggregated[f'{metric_name}_std'] = np.std(values)
                aggregated[f'{metric_name}_min'] = np.min(values)
                aggregated[f'{metric_name}_max'] = np.max(values)
                aggregated[f'{metric_name}_median'] = np.median(values)
                
                # Intervalle de confiance (95%)
                if len(values) > 1:
                    try:
                        confidence_level = config.CONFIDENCE_LEVEL
                        sem_value = stats.sem(values)
                        # Vérifier que sem_value est valide
                        if not (np.isnan(sem_value) or np.isinf(sem_value) or sem_value <= 0):
                            ci = stats.t.interval(confidence_level, len(values) - 1,
                                                 loc=np.mean(values),
                                                 scale=sem_value)
                            if not (np.any(np.isnan(ci)) or np.any(np.isinf(ci))):
                                aggregated[f'{metric_name}_ci_lower'] = ci[0]
                                aggregated[f'{metric_name}_ci_upper'] = ci[1]
                    except (ValueError, RuntimeWarning):
                        # Si le calcul de l'intervalle de confiance échoue, ignorer
                        pass
        
        aggregated['num_runs'] = len(results)
        
        return aggregated
    
    def compare_with_theory(self, 
                           simulation_results: List[Dict[str, Any]],
                           theory_metrics: Dict[str, float]) -> Dict[str, Any]:
        """
        Compare les résultats de simulation avec la théorie
        
        Args:
            simulation_results: Liste de résultats de simulation
            theory_metrics: Métriques théoriques
        
        Returns:
            Dictionnaire avec la comparaison
        """
        # Calculer les statistiques agrégées
        aggregated = self.calculate_statistics(simulation_results)
        
        comparison = {}
        
        # Comparer les métriques clés
        metric_mapping = {
            'L': 'mean_system_length_mean',
            'Lq': 'mean_queue_length_mean',
            'W': 'mean_time_in_system_mean',
            'Wq': 'mean_waiting_time_mean'
        }
        
        for theory_key, sim_key in metric_mapping.items():
            if theory_key in theory_metrics and sim_key in aggregated:
                theory_val = theory_metrics[theory_key]
                sim_mean = aggregated[sim_key]
                sim_std = aggregated.get(f'{sim_key.replace("_mean", "")}_std', 0)
                
                if theory_val > 0:
                    comparison[f'{theory_key}_ratio'] = sim_mean / theory_val
                    comparison[f'{theory_key}_difference'] = sim_mean - theory_val
                    comparison[f'{theory_key}_relative_error'] = abs(sim_mean - theory_val) / theory_val * 100
                    
                    # Test statistique : la théorie est-elle dans l'intervalle de confiance ?
                    ci_lower = aggregated.get(f'{sim_key.replace("_mean", "")}_ci_lower', sim_mean - sim_std)
                    ci_upper = aggregated.get(f'{sim_key.replace("_mean", "")}_ci_upper', sim_mean + sim_std)
                    
                    comparison[f'{theory_key}_theory_in_ci'] = ci_lower <= theory_val <= ci_upper
        
        comparison['aggregated_metrics'] = aggregated
        
        return comparison
    
    def run_full_benchmark(self,
                          num_runs: int = None,
                          simulation_time: float = None,
                          warmup_time: float = None) -> Dict[str, Any]:
        """
        Exécute un benchmark complet avec comparaison théorie/simulation
        
        Args:
            num_runs: Nombre de runs
            simulation_time: Temps de simulation
            warmup_time: Temps de warm-up
        
        Returns:
            Dictionnaire avec tous les résultats du benchmark
        """
        # Exécuter les simulations
        simulation_results = self.run_multiple_simulations(
            num_runs=num_runs,
            simulation_time=simulation_time,
            warmup_time=warmup_time
        )
        
        # Calculer les statistiques
        statistics = self.calculate_statistics(simulation_results)
        
        # Comparer avec la théorie si disponible
        comparison = None
        if self.theory_model:
            theory_metrics = self.theory_model.get_all_metrics()
            comparison = self.compare_with_theory(simulation_results, theory_metrics)
        
        return {
            'simulation_results': simulation_results,
            'statistics': statistics,
            'theory_comparison': comparison,
            'num_runs': len(simulation_results)
        }

