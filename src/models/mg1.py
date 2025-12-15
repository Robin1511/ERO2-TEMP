"""
Modèle théorique M/G/1 - File d'attente avec service général
Arrivées Poisson, Service avec distribution générale, 1 serveur
"""

import numpy as np
from typing import Dict, Callable, Optional


class MG1Model:
    """
    Modèle M/G/1 pour l'analyse théorique d'un système avec service général
    """
    
    def __init__(self, 
                 lambda_arrival: float, 
                 mean_service_time: float,
                 variance_service_time: Optional[float] = None,
                 service_distribution: Optional[str] = None):
        """
        Initialise le modèle M/G/1
        
        Args:
            lambda_arrival: Taux d'arrivée (lambda)
            mean_service_time: Temps de service moyen (E[S])
            variance_service_time: Variance du temps de service (Var[S])
            service_distribution: Type de distribution ('exponential', 'deterministic', 'erlang', 'custom')
        
        Raises:
            ValueError: Si les paramètres ne respectent pas les conditions de stabilité
        """
        if lambda_arrival <= 0 or mean_service_time <= 0:
            raise ValueError("Les paramètres doivent être strictement positifs")
        
        self.lambda_arrival = lambda_arrival
        self.mean_service_time = mean_service_time
        self.mu_service = 1.0 / mean_service_time  # Taux de service
        
        # Déterminer la variance selon la distribution
        if variance_service_time is not None:
            self.variance_service_time = variance_service_time
        elif service_distribution == 'exponential':
            # Pour exponentielle: Var = E[S]²
            self.variance_service_time = mean_service_time ** 2
        elif service_distribution == 'deterministic':
            # Pour déterministe: Var = 0
            self.variance_service_time = 0.0
        elif service_distribution == 'erlang':
            # Approximation pour Erlang avec k=2: Var = E[S]²/2
            self.variance_service_time = (mean_service_time ** 2) / 2
        else:
            # Par défaut, utiliser la variance de l'exponentielle
            self.variance_service_time = mean_service_time ** 2
        
        self.rho = lambda_arrival * mean_service_time  # Taux d'utilisation
        
        if self.rho >= 1:
            raise ValueError(
                f"Le système n'est pas stable: ρ = {self.rho:.3f} >= 1. "
                f"Le taux d'arrivée doit être inférieur au taux de service."
            )
        
        self.service_distribution = service_distribution or 'exponential'
    
    def _get_coefficient_of_variation_squared(self) -> float:
        """
        Calcule le carré du coefficient de variation du temps de service
        
        Returns:
            C² = Var[S] / E[S]²
        """
        return self.variance_service_time / (self.mean_service_time ** 2)
    
    def is_stable(self) -> bool:
        """
        Vérifie si le système est stable
        
        Returns:
            True si le système est stable (ρ < 1)
        """
        return self.rho < 1
    
    def get_utilization(self) -> float:
        """
        Retourne le taux d'utilisation du serveur
        
        Returns:
            Taux d'utilisation ρ
        """
        return self.rho
    
    def get_average_customers_in_queue(self) -> float:
        """
        Nombre moyen de clients dans la file d'attente (Lq) - Formule de Pollaczek-Khintchine
        
        Returns:
            Lq = (ρ²(1 + C²)) / (2(1 - ρ))
        """
        c_squared = self._get_coefficient_of_variation_squared()
        return (self.rho ** 2 * (1 + c_squared)) / (2 * (1 - self.rho))
    
    def get_average_customers_in_system(self) -> float:
        """
        Nombre moyen de clients dans le système (L)
        
        Returns:
            L = Lq + ρ
        """
        return self.get_average_customers_in_queue() + self.rho
    
    def get_average_waiting_time(self) -> float:
        """
        Temps d'attente moyen dans la file (Wq)
        
        Returns:
            Wq = Lq / λ
        """
        return self.get_average_customers_in_queue() / self.lambda_arrival
    
    def get_average_time_in_system(self) -> float:
        """
        Temps de séjour moyen dans le système (W)
        
        Returns:
            W = Wq + E[S]
        """
        return self.get_average_waiting_time() + self.mean_service_time
    
    def get_all_metrics(self) -> Dict[str, float]:
        """
        Retourne toutes les métriques théoriques du modèle
        
        Returns:
            Dictionnaire avec toutes les métriques
        """
        return {
            'rho': self.rho,
            'is_stable': self.is_stable(),
            'L': self.get_average_customers_in_system(),
            'Lq': self.get_average_customers_in_queue(),
            'W': self.get_average_time_in_system(),
            'Wq': self.get_average_waiting_time(),
            'mean_service_time': self.mean_service_time,
            'variance_service_time': self.variance_service_time,
            'coefficient_of_variation_squared': self._get_coefficient_of_variation_squared(),
            'lambda': self.lambda_arrival,
            'mu': self.mu_service,
            'service_distribution': self.service_distribution
        }
    
    def compare_with_mm1(self) -> Dict[str, float]:
        """
        Compare les résultats avec un modèle M/M/1 équivalent
        
        Returns:
            Dictionnaire avec les différences de métriques
        """
        from .mm1 import MM1Model
        
        mm1_model = MM1Model(self.lambda_arrival, self.mu_service)
        mm1_metrics = mm1_model.get_all_metrics()
        mg1_metrics = self.get_all_metrics()
        
        return {
            'Lq_ratio': mg1_metrics['Lq'] / mm1_metrics['Lq'],
            'Wq_ratio': mg1_metrics['Wq'] / mm1_metrics['Wq'],
            'Lq_difference': mg1_metrics['Lq'] - mm1_metrics['Lq'],
            'Wq_difference': mg1_metrics['Wq'] - mm1_metrics['Wq']
        }

