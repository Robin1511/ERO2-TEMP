"""
Gestion des événements pour la simulation
"""

from dataclasses import dataclass
from typing import Optional
import simpy


@dataclass
class Customer:
    """
    Représente un client dans le système
    """
    id: int
    arrival_time: float
    service_start_time: Optional[float] = None
    service_end_time: Optional[float] = None
    
    @property
    def waiting_time(self) -> float:
        """Temps d'attente dans la file"""
        if self.service_start_time is None:
            return 0.0
        return self.service_start_time - self.arrival_time
    
    @property
    def service_time(self) -> float:
        """Temps de service"""
        if self.service_end_time is None or self.service_start_time is None:
            return 0.0
        return self.service_end_time - self.service_start_time
    
    @property
    def time_in_system(self) -> float:
        """Temps total dans le système"""
        if self.service_end_time is None:
            return 0.0
        return self.service_end_time - self.arrival_time


class ArrivalEvent:
    """
    Événement d'arrivée d'un client
    """
    pass


class ServiceEvent:
    """
    Événement de fin de service d'un client
    """
    pass

