"""
Modèle théorique M/M/1 - File d'attente avec un serveur
Arrivées Poisson, Service exponentiel, 1 serveur
"""

import numpy as np
from typing import Dict, Optional


class MM1Model:
    """
    Modèle M/M/1 pour l'analyse théorique d'un système d'attente simple
    """
    
    def __init__(self, lambda_arrival: float, mu_service: float):
        """
        Initialise le modèle M/M/1
        
        Args:
            lambda_arrival: Taux d'arrivée (lambda)
            mu_service: Taux de service (mu)
        
        Raises:
            ValueError: Si les paramètres ne respectent pas les conditions de stabilité
        """
        if lambda_arrival <= 0 or mu_service <= 0:
            raise ValueError("Les taux doivent être strictement positifs")
        
        self.lambda_arrival = lambda_arrival
        self.mu_service = mu_service
        self.rho = lambda_arrival / mu_service  # Taux d'utilisation
        
        if self.rho >= 1:
            raise ValueError(
                f"Le système n'est pas stable: ρ = {self.rho:.3f} >= 1. "
                f"Le taux d'arrivée doit être inférieur au taux de service."
            )
    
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
    
    def get_probability_n_customers(self, n: int) -> float:
        """
        Probabilité d'avoir exactement n clients dans le système
        
        Args:
            n: Nombre de clients
        
        Returns:
            Probabilité P(N = n)
        """
        return (1 - self.rho) * (self.rho ** n)
    
    def get_average_customers_in_system(self) -> float:
        """
        Nombre moyen de clients dans le système (L)
        
        Returns:
            L = ρ / (1 - ρ)
        """
        return self.rho / (1 - self.rho)
    
    def get_average_customers_in_queue(self) -> float:
        """
        Nombre moyen de clients dans la file d'attente (Lq)
        
        Returns:
            Lq = ρ² / (1 - ρ)
        """
        return (self.rho ** 2) / (1 - self.rho)
    
    def get_average_waiting_time(self) -> float:
        """
        Temps d'attente moyen dans la file (Wq)
        
        Returns:
            Wq = ρ / (μ(1 - ρ))
        """
        return self.rho / (self.mu_service * (1 - self.rho))
    
    def get_average_time_in_system(self) -> float:
        """
        Temps de séjour moyen dans le système (W)
        
        Returns:
            W = 1 / (μ(1 - ρ))
        """
        return 1 / (self.mu_service * (1 - self.rho))
    
    def get_probability_waiting(self) -> float:
        """
        Probabilité qu'un client doive attendre
        
        Returns:
            P(W > 0) = ρ
        """
        return self.rho
    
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
            'P_waiting': self.get_probability_waiting(),
            'lambda': self.lambda_arrival,
            'mu': self.mu_service
        }
    
    def get_percentile_waiting_time(self, percentile: float) -> float:
        """
        Calcule le percentile du temps d'attente
        
        Args:
            percentile: Percentile souhaité (entre 0 et 1)
        
        Returns:
            Temps d'attente au percentile donné
        """
        if not 0 < percentile < 1:
            raise ValueError("Le percentile doit être entre 0 et 1")
        
        # Pour M/M/1, le temps d'attente suit une distribution exponentielle
        # avec paramètre μ(1-ρ)
        rate = self.mu_service * (1 - self.rho)
        return -np.log(1 - percentile) / rate

