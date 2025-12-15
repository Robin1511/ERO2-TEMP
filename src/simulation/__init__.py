"""
Simulation événementielle de systèmes d'attente
"""

from .simulator import QueueSimulator
from .events import Customer, ArrivalEvent, ServiceEvent

__all__ = ['QueueSimulator', 'Customer', 'ArrivalEvent', 'ServiceEvent']

