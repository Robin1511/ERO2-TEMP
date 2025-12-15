"""
Modèle théorique M/M/c - File d'attente avec c serveurs
Arrivées Poisson, Service exponentiel, c serveurs
"""

import numpy as np
from scipy.special import factorial
from typing import Dict, Optional


class MMCModel:
    """
    Modèle M/M/c pour l'analyse théorique d'un système d'attente multi-serveurs
    """
    
    def __init__(self, lambda_arrival: float, mu_service: float, c: int):
        """
        Initialise le modèle M/M/c
        
        Args:
            lambda_arrival: Taux d'arrivée (lambda)
            mu_service: Taux de service par serveur (mu)
            c: Nombre de serveurs
        
        Raises:
            ValueError: Si les paramètres ne respectent pas les conditions de stabilité
        """
        if lambda_arrival <= 0 or mu_service <= 0 or c < 1:
            raise ValueError("Les paramètres doivent être positifs et c >= 1")
        
        self.lambda_arrival = lambda_arrival
        self.mu_service = mu_service
        self.c = c
        self.rho = lambda_arrival / (c * mu_service)  # Taux d'utilisation
        
        if self.rho >= 1:
            raise ValueError(
                f"Le système n'est pas stable: ρ = {self.rho:.3f} >= 1. "
                f"Le taux d'arrivée doit être inférieur à c*μ."
            )
    
    def _calculate_p0(self) -> float:
        """
        Calcule la probabilité que le système soit vide (P0)
        
        Returns:
            Probabilité P0
        """
        rho = self.rho
        c = self.c
        lambda_mu = self.lambda_arrival / self.mu_service
        
        # Somme pour n = 0 à c-1
        sum_term = sum((lambda_mu ** n) / factorial(n) for n in range(c))
        
        # Terme pour n >= c
        second_term = ((lambda_mu ** c) / factorial(c)) * (1 / (1 - rho))
        
        return 1 / (sum_term + second_term)
    
    def is_stable(self) -> bool:
        """
        Vérifie si le système est stable
        
        Returns:
            True si le système est stable (ρ < 1)
        """
        return self.rho < 1
    
    def get_utilization(self) -> float:
        """
        Retourne le taux d'utilisation des serveurs
        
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
        p0 = self._calculate_p0()
        lambda_mu = self.lambda_arrival / self.mu_service
        
        if n < self.c:
            return ((lambda_mu ** n) / factorial(n)) * p0
        else:
            return ((lambda_mu ** n) / (factorial(self.c) * (self.c ** (n - self.c)))) * p0
    
    def get_probability_waiting(self) -> float:
        """
        Probabilité qu'un client doive attendre (formule d'Erlang C)
        
        Returns:
            P(W > 0) = C(c, λ/μ)
        """
        p0 = self._calculate_p0()
        lambda_mu = self.lambda_arrival / self.mu_service
        rho = self.rho
        
        numerator = ((lambda_mu ** self.c) / factorial(self.c)) * (1 / (1 - rho))
        return numerator * p0
    
    def get_average_customers_in_queue(self) -> float:
        """
        Nombre moyen de clients dans la file d'attente (Lq)
        
        Returns:
            Lq = (ρ * C(c, λ/μ)) / (1 - ρ)
        """
        p_waiting = self.get_probability_waiting()
        return (self.rho * p_waiting) / (1 - self.rho)
    
    def get_average_customers_in_system(self) -> float:
        """
        Nombre moyen de clients dans le système (L)
        
        Returns:
            L = Lq + λ/μ
        """
        return self.get_average_customers_in_queue() + (self.lambda_arrival / self.mu_service)
    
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
            W = Wq + 1/μ
        """
        return self.get_average_waiting_time() + (1 / self.mu_service)
    
    def get_all_metrics(self) -> Dict[str, float]:
        """
        Retourne toutes les métriques théoriques du modèle
        
        Returns:
            Dictionnaire avec toutes les métriques
        """
        return {
            'rho': self.rho,
            'c': self.c,
            'is_stable': self.is_stable(),
            'L': self.get_average_customers_in_system(),
            'Lq': self.get_average_customers_in_queue(),
            'W': self.get_average_time_in_system(),
            'Wq': self.get_average_waiting_time(),
            'P_waiting': self.get_probability_waiting(),
            'P0': self._calculate_p0(),
            'lambda': self.lambda_arrival,
            'mu': self.mu_service
        }
    
    def optimize_servers(self, 
                        cost_per_server: float = 1.0,
                        cost_per_waiting_time: float = 1.0) -> Dict[str, float]:
        """
        Trouve le nombre optimal de serveurs en minimisant un coût
        
        Args:
            cost_per_server: Coût par serveur
            cost_per_waiting_time: Coût par unité de temps d'attente
        
        Returns:
            Dictionnaire avec le nombre optimal de serveurs et le coût total
        """
        min_cost = float('inf')
        optimal_c = self.c
        
        # Chercher autour du nombre actuel de serveurs
        for c_test in range(max(1, self.c - 5), self.c + 10):
            try:
                model_test = MMCModel(self.lambda_arrival, self.mu_service, c_test)
                if model_test.is_stable():
                    cost = (c_test * cost_per_server + 
                           model_test.get_average_waiting_time() * 
                           self.lambda_arrival * cost_per_waiting_time)
                    
                    if cost < min_cost:
                        min_cost = cost
                        optimal_c = c_test
            except ValueError:
                continue
        
        return {
            'optimal_c': optimal_c,
            'min_cost': min_cost,
            'current_c': self.c
        }

