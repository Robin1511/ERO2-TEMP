"""
Générateurs de distributions probabilistes pour les systèmes d'attente
"""

import numpy as np
from typing import Callable, Optional


class DistributionGenerator:
    """
    Générateur de distributions probabilistes utilisées dans les systèmes d'attente
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialise le générateur avec un seed optionnel
        
        Args:
            seed: Seed pour la reproductibilité
        """
        self.rng = np.random.default_rng(seed)
    
    def exponential(self, rate: float, size: Optional[int] = None) -> np.ndarray:
        """
        Génère des valeurs selon une distribution exponentielle
        
        Args:
            rate: Taux de la distribution (lambda ou mu)
            size: Nombre de valeurs à générer (None pour une seule valeur)
        
        Returns:
            Array de valeurs exponentielles
        """
        if size is None:
            return self.rng.exponential(scale=1.0/rate)
        return self.rng.exponential(scale=1.0/rate, size=size)
    
    def poisson(self, rate: float, size: Optional[int] = None) -> np.ndarray:
        """
        Génère des valeurs selon une distribution de Poisson
        
        Args:
            rate: Taux de la distribution
            size: Nombre de valeurs à générer
        
        Returns:
            Array de valeurs de Poisson
        """
        if size is None:
            return self.rng.poisson(lam=rate)
        return self.rng.poisson(lam=rate, size=size)
    
    def uniform(self, low: float, high: float, size: Optional[int] = None) -> np.ndarray:
        """
        Génère des valeurs selon une distribution uniforme
        
        Args:
            low: Borne inférieure
            high: Borne supérieure
            size: Nombre de valeurs à générer
        
        Returns:
            Array de valeurs uniformes
        """
        if size is None:
            return self.rng.uniform(low=low, high=high)
        return self.rng.uniform(low=low, high=high, size=size)
    
    def normal(self, mean: float, std: float, size: Optional[int] = None) -> np.ndarray:
        """
        Génère des valeurs selon une distribution normale
        
        Args:
            mean: Moyenne
            std: Écart-type
            size: Nombre de valeurs à générer
        
        Returns:
            Array de valeurs normales
        """
        if size is None:
            return self.rng.normal(loc=mean, scale=std)
        return self.rng.normal(loc=mean, scale=std, size=size)
    
    def erlang(self, shape: int, rate: float, size: Optional[int] = None) -> np.ndarray:
        """
        Génère des valeurs selon une distribution d'Erlang
        
        Args:
            shape: Paramètre de forme (k)
            rate: Taux (lambda)
            size: Nombre de valeurs à générer
        
        Returns:
            Array de valeurs d'Erlang
        """
        if size is None:
            return self.rng.gamma(shape=shape, scale=1.0/rate)
        return self.rng.gamma(shape=shape, scale=1.0/rate, size=size)
    
    def custom_distribution(self, 
                           generator: Callable[[], float], 
                           size: Optional[int] = None) -> np.ndarray:
        """
        Génère des valeurs selon une distribution personnalisée
        
        Args:
            generator: Fonction génératrice qui retourne une valeur
            size: Nombre de valeurs à générer
        
        Returns:
            Array de valeurs générées
        """
        if size is None:
            return np.array([generator()])
        return np.array([generator() for _ in range(size)])

