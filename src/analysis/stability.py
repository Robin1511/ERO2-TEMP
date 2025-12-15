"""
Analyse de stabilité des systèmes d'attente
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from scipy import stats


class StabilityAnalyzer:
    """
    Analyse la stabilité et la convergence des systèmes d'attente
    """
    
    @staticmethod
    def check_stability_condition(lambda_arrival: float,
                                 mu_service: float,
                                 num_servers: int = 1) -> Dict[str, Any]:
        """
        Vérifie la condition de stabilité théorique
        
        Args:
            lambda_arrival: Taux d'arrivée
            mu_service: Taux de service par serveur
            num_servers: Nombre de serveurs
        
        Returns:
            Dictionnaire avec les résultats de l'analyse de stabilité
        """
        rho = lambda_arrival / (num_servers * mu_service)
        is_stable = rho < 1
        
        return {
            'rho': rho,
            'is_stable': is_stable,
            'stability_margin': 1 - rho if is_stable else rho - 1,
            'lambda': lambda_arrival,
            'mu': mu_service,
            'num_servers': num_servers,
            'capacity': num_servers * mu_service
        }
    
    @staticmethod
    def analyze_convergence(queue_length_history: List[Tuple[float, int]],
                           window_size: int = 100) -> Dict[str, Any]:
        """
        Analyse la convergence vers le régime stationnaire
        
        Args:
            queue_length_history: Historique de la longueur de file (time, length)
            window_size: Taille de la fenêtre pour l'analyse
        
        Returns:
            Dictionnaire avec les résultats de convergence
        """
        if len(queue_length_history) < window_size * 2:
            return {
                'converged': False,
                'reason': 'Insufficient data'
            }
        
        # Extraire les longueurs de file
        lengths = [l for _, l in queue_length_history]
        
        # Calculer les moyennes glissantes
        windows = []
        for i in range(len(lengths) - window_size):
            window = lengths[i:i + window_size]
            windows.append(np.mean(window))
        
        # Vérifier si la variance diminue (signe de convergence)
        if len(windows) < 2:
            return {
                'converged': False,
                'reason': 'Insufficient windows'
            }
        
        # Diviser en deux moitiés
        mid_point = len(windows) // 2
        first_half = windows[:mid_point]
        second_half = windows[mid_point:]
        
        mean_first = np.mean(first_half)
        mean_second = np.mean(second_half)
        std_first = np.std(first_half)
        std_second = np.std(second_half)
        
        # Test de convergence : la différence des moyennes doit être petite
        # par rapport à la moyenne globale
        mean_global = np.mean(windows)
        relative_diff = abs(mean_first - mean_second) / max(mean_global, 1e-10)
        
        # Test statistique (test t pour comparer les deux moitiés)
        if len(first_half) > 1 and len(second_half) > 1:
            t_stat, p_value = stats.ttest_ind(first_half, second_half)
        else:
            t_stat, p_value = None, None
        
        converged = relative_diff < 0.1  # Seuil de 10%
        
        return {
            'converged': converged,
            'mean_first_half': mean_first,
            'mean_second_half': mean_second,
            'relative_difference': relative_diff,
            't_statistic': t_stat,
            'p_value': p_value,
            'std_first_half': std_first,
            'std_second_half': std_second
        }
    
    @staticmethod
    def analyze_transient_vs_stationary(results: Dict[str, Any],
                                       warmup_time: float) -> Dict[str, Any]:
        """
        Compare le comportement transitoire et stationnaire
        
        Args:
            results: Résultats de simulation
            warmup_time: Temps de warm-up
        
        Returns:
            Dictionnaire avec la comparaison
        """
        waiting_times = results.get('waiting_times', [])
        arrival_times = [c.arrival_time for c in results.get('customers', []) 
                        if hasattr(c, 'arrival_time')]
        
        if not waiting_times or not arrival_times:
            return {
                'transient_mean': 0.0,
                'stationary_mean': 0.0,
                'difference': 0.0
            }
        
        # Séparer les périodes transitoire et stationnaire
        transient_waiting = []
        stationary_waiting = []
        
        for i, arrival_time in enumerate(arrival_times):
            if i < len(waiting_times):
                if arrival_time < warmup_time:
                    transient_waiting.append(waiting_times[i])
                else:
                    stationary_waiting.append(waiting_times[i])
        
        transient_mean = np.mean(transient_waiting) if transient_waiting else 0.0
        stationary_mean = np.mean(stationary_waiting) if stationary_waiting else 0.0
        
        return {
            'transient_mean': transient_mean,
            'stationary_mean': stationary_mean,
            'difference': abs(transient_mean - stationary_mean),
            'relative_difference': abs(transient_mean - stationary_mean) / max(stationary_mean, 1e-10) * 100
        }
    
    @staticmethod
    def analyze_sensitivity(lambda_range: List[float],
                           mu: float,
                           num_servers: int = 1,
                           metric_func: callable = None) -> Dict[str, Any]:
        """
        Analyse la sensibilité aux paramètres
        
        Args:
            lambda_range: Plage de valeurs de lambda à tester
            mu: Taux de service fixe
            num_servers: Nombre de serveurs
            metric_func: Fonction qui calcule une métrique pour un lambda donné
        
        Returns:
            Dictionnaire avec les résultats de sensibilité
        """
        if metric_func is None:
            def default_metric(lam):
                rho = lam / (num_servers * mu)
                if rho >= 1:
                    return float('inf')
                return rho / (1 - rho)  # L pour M/M/1
            metric_func = default_metric
        
        results = []
        for lam in lambda_range:
            try:
                metric_value = metric_func(lam)
                results.append({
                    'lambda': lam,
                    'rho': lam / (num_servers * mu),
                    'metric_value': metric_value,
                    'is_stable': lam < num_servers * mu
                })
            except:
                results.append({
                    'lambda': lam,
                    'rho': lam / (num_servers * mu),
                    'metric_value': float('inf'),
                    'is_stable': False
                })
        
        return {
            'sensitivity_results': results,
            'critical_lambda': num_servers * mu,
            'stable_range': [r for r in results if r['is_stable']]
        }

