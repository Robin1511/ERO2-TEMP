"""
Calcul des métriques de performance pour les systèmes d'attente
"""

import numpy as np
from typing import Dict, List, Any, Optional


class MetricsCalculator:
    """
    Calcule les métriques de performance à partir des résultats de simulation
    """
    
    @staticmethod
    def calculate_basic_metrics(results: Dict[str, Any]) -> Dict[str, float]:
        """
        Calcule les métriques de base
        
        Args:
            results: Résultats de simulation
        
        Returns:
            Dictionnaire avec les métriques calculées
        """
        waiting_times = results.get('waiting_times', [])
        service_times = results.get('service_times', [])
        times_in_system = results.get('times_in_system', [])
        
        metrics = {}
        
        # Métriques de temps d'attente
        if waiting_times:
            metrics['mean_waiting_time'] = np.mean(waiting_times)
            metrics['median_waiting_time'] = np.median(waiting_times)
            metrics['std_waiting_time'] = np.std(waiting_times)
            metrics['min_waiting_time'] = np.min(waiting_times)
            metrics['max_waiting_time'] = np.max(waiting_times)
            
            # Percentiles
            metrics['p50_waiting_time'] = np.percentile(waiting_times, 50)
            metrics['p90_waiting_time'] = np.percentile(waiting_times, 90)
            metrics['p95_waiting_time'] = np.percentile(waiting_times, 95)
            metrics['p99_waiting_time'] = np.percentile(waiting_times, 99)
        else:
            metrics.update({
                'mean_waiting_time': 0.0,
                'median_waiting_time': 0.0,
                'std_waiting_time': 0.0,
                'min_waiting_time': 0.0,
                'max_waiting_time': 0.0,
                'p50_waiting_time': 0.0,
                'p90_waiting_time': 0.0,
                'p95_waiting_time': 0.0,
                'p99_waiting_time': 0.0
            })
        
        # Métriques de temps de service
        if service_times:
            metrics['mean_service_time'] = np.mean(service_times)
            metrics['median_service_time'] = np.median(service_times)
            metrics['std_service_time'] = np.std(service_times)
        else:
            metrics.update({
                'mean_service_time': 0.0,
                'median_service_time': 0.0,
                'std_service_time': 0.0
            })
        
        # Métriques de temps dans le système
        if times_in_system:
            metrics['mean_time_in_system'] = np.mean(times_in_system)
            metrics['median_time_in_system'] = np.median(times_in_system)
            metrics['std_time_in_system'] = np.std(times_in_system)
            metrics['p50_time_in_system'] = np.percentile(times_in_system, 50)
            metrics['p90_time_in_system'] = np.percentile(times_in_system, 90)
            metrics['p95_time_in_system'] = np.percentile(times_in_system, 95)
            metrics['p99_time_in_system'] = np.percentile(times_in_system, 99)
        else:
            metrics.update({
                'mean_time_in_system': 0.0,
                'median_time_in_system': 0.0,
                'std_time_in_system': 0.0,
                'p50_time_in_system': 0.0,
                'p90_time_in_system': 0.0,
                'p95_time_in_system': 0.0,
                'p99_time_in_system': 0.0
            })
        
        # Métriques de débit
        total_arrivals = results.get('total_arrivals', 0)
        total_served = results.get('total_served', 0)
        simulation_time = results.get('simulation_time', 1.0)
        
        metrics['arrival_rate'] = total_arrivals / simulation_time
        metrics['throughput'] = total_served / simulation_time
        metrics['utilization'] = metrics['throughput'] * metrics['mean_service_time']
        
        # Métriques de blocage
        metrics['blocked_customers'] = results.get('blocked_customers', 0)
        metrics['blocking_rate'] = results.get('blocking_rate', 0.0)
        
        return metrics
    
    @staticmethod
    def calculate_queue_metrics(results: Dict[str, Any]) -> Dict[str, float]:
        """
        Calcule les métriques liées à la file d'attente
        
        Args:
            results: Résultats de simulation
        
        Returns:
            Dictionnaire avec les métriques de file
        """
        queue_length_history = results.get('queue_length_history', [])
        system_length_history = results.get('system_length_history', [])
        
        metrics = {}
        
        # Longueur moyenne de la file
        if queue_length_history:
            total_area = 0.0
            for i in range(len(queue_length_history) - 1):
                t1, l1 = queue_length_history[i]
                t2, l2 = queue_length_history[i + 1]
                total_area += l1 * (t2 - t1)
            
            total_time = queue_length_history[-1][0] - queue_length_history[0][0] if queue_length_history else 1.0
            metrics['mean_queue_length'] = total_area / total_time if total_time > 0 else 0.0
            
            # Longueur maximale de la file
            metrics['max_queue_length'] = max(l for _, l in queue_length_history)
        else:
            metrics['mean_queue_length'] = 0.0
            metrics['max_queue_length'] = 0.0
        
        # Nombre moyen de clients dans le système
        if system_length_history:
            total_area = 0.0
            for i in range(len(system_length_history) - 1):
                t1, l1 = system_length_history[i]
                t2, l2 = system_length_history[i + 1]
                total_area += l1 * (t2 - t1)
            
            total_time = system_length_history[-1][0] - system_length_history[0][0] if system_length_history else 1.0
            metrics['mean_system_length'] = total_area / total_time if total_time > 0 else 0.0
            
            # Nombre maximal de clients dans le système
            metrics['max_system_length'] = max(l for _, l in system_length_history)
        else:
            metrics['mean_system_length'] = 0.0
            metrics['max_system_length'] = 0.0
        
        return metrics
    
    @staticmethod
    def calculate_all_metrics(results: Dict[str, Any]) -> Dict[str, float]:
        """
        Calcule toutes les métriques disponibles
        
        Args:
            results: Résultats de simulation
        
        Returns:
            Dictionnaire avec toutes les métriques
        """
        basic_metrics = MetricsCalculator.calculate_basic_metrics(results)
        queue_metrics = MetricsCalculator.calculate_queue_metrics(results)
        
        return {**basic_metrics, **queue_metrics}
    
    @staticmethod
    def compare_with_theory(simulation_metrics: Dict[str, float],
                           theory_metrics: Dict[str, float]) -> Dict[str, float]:
        """
        Compare les métriques de simulation avec les métriques théoriques
        
        Args:
            simulation_metrics: Métriques de simulation
            theory_metrics: Métriques théoriques
        
        Returns:
            Dictionnaire avec les différences et ratios
        """
        comparison = {}
        
        # Comparer les métriques communes
        for key in ['L', 'Lq', 'W', 'Wq']:
            sim_key = f'mean_{"system" if key == "L" else "queue" if key == "Lq" else "time_in_system" if key == "W" else "waiting_time"}'
            if key == 'L':
                sim_key = 'mean_system_length'
            elif key == 'Lq':
                sim_key = 'mean_queue_length'
            elif key == 'W':
                sim_key = 'mean_time_in_system'
            elif key == 'Wq':
                sim_key = 'mean_waiting_time'
            
            if key in theory_metrics and sim_key in simulation_metrics:
                theory_val = theory_metrics[key]
                sim_val = simulation_metrics[sim_key]
                
                if theory_val > 0:
                    comparison[f'{key}_ratio'] = sim_val / theory_val
                    comparison[f'{key}_difference'] = sim_val - theory_val
                    comparison[f'{key}_relative_error'] = abs(sim_val - theory_val) / theory_val * 100
        
        return comparison

