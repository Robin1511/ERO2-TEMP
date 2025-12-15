"""
Simulateur de systèmes d'attente utilisant SimPy
"""

import sys
import simpy
import numpy as np
from typing import List, Callable, Optional, Dict, Any
from collections import deque
from pathlib import Path

# Ajouter le répertoire racine au path pour importer config
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
import config

from .events import Customer


class QueueSimulator:
    """
    Simulateur de file d'attente avec SimPy
    """
    
    def __init__(self,
                 lambda_arrival: float,
                 service_distribution: Callable[[], float],
                 num_servers: int = 1,
                 queue_capacity: Optional[int] = None,
                 seed: Optional[int] = None):
        """
        Initialise le simulateur
        
        Args:
            lambda_arrival: Taux d'arrivée (pour générer les inter-arrivées)
            service_distribution: Fonction qui génère un temps de service
            num_servers: Nombre de serveurs
            queue_capacity: Capacité maximale de la file (None = illimitée)
            seed: Seed pour la reproductibilité
        """
        self.lambda_arrival = lambda_arrival
        self.service_distribution = service_distribution
        self.num_servers = num_servers
        self.queue_capacity = queue_capacity
        self.seed = seed
        
        # Statistiques collectées
        self.customers: List[Customer] = []
        self.blocked_customers = 0
        self.total_arrivals = 0
        
        # Pour calculer les métriques en temps réel
        self.current_queue_length = 0
        self.current_system_length = 0
        self.queue_length_history: List[tuple] = []  # (time, length)
        self.system_length_history: List[tuple] = []  # (time, length)
    
    def _generate_interarrival_time(self) -> float:
        """
        Génère le temps jusqu'à la prochaine arrivée (exponentiel)
        
        Returns:
            Temps jusqu'à la prochaine arrivée
        """
        return np.random.exponential(1.0 / self.lambda_arrival)
    
    def _generate_service_time(self) -> float:
        """
        Génère un temps de service
        
        Returns:
            Temps de service
        """
        return self.service_distribution()
    
    def _customer_process(self, env: simpy.Environment, customer: Customer):
        """
        Processus pour un client dans le système
        
        Args:
            env: Environnement SimPy
            customer: Client à traiter
        """
        # Arrivée dans le système
        arrival_time = env.now
        customer.arrival_time = arrival_time
        
        # Mettre à jour les statistiques du système
        self.current_system_length += 1
        self.system_length_history.append((arrival_time, self.current_system_length))
        
        # Vérifier si la file est pleine (si capacité limitée)
        if self.queue_capacity is not None:
            if self.current_queue_length >= self.queue_capacity:
                self.blocked_customers += 1
                self.current_system_length -= 1
                self.system_length_history.append((arrival_time, self.current_system_length))
                return  # Client bloqué
        
        # Le client entre dans la file d'attente
        self.current_queue_length += 1
        self.queue_length_history.append((arrival_time, self.current_queue_length))
        
        # Attendre un serveur disponible
        with self.server_resource.request() as request:
            yield request
            
            # Service commence - le client quitte la file
            service_start_time = env.now
            customer.service_start_time = service_start_time
            
            # Mettre à jour les statistiques
            self.current_queue_length = max(0, self.current_queue_length - 1)
            self.queue_length_history.append((service_start_time, self.current_queue_length))
            
            # Générer le temps de service
            service_time = self._generate_service_time()
            
            # Attendre la fin du service
            yield env.timeout(service_time)
            
            # Service terminé - le client quitte le système
            service_end_time = env.now
            customer.service_end_time = service_end_time
            
            # Mettre à jour les statistiques
            self.current_system_length -= 1
            self.system_length_history.append((service_end_time, self.current_system_length))
    
    def _arrival_process(self, env: simpy.Environment):
        """
        Processus d'arrivée des clients
        
        Args:
            env: Environnement SimPy
        """
        customer_id = 0
        
        while True:
            # Générer le temps jusqu'à la prochaine arrivée
            interarrival_time = self._generate_interarrival_time()
            yield env.timeout(interarrival_time)
            
            # Créer un nouveau client
            customer = Customer(id=customer_id, arrival_time=env.now)
            customer_id += 1
            self.total_arrivals += 1
            
            # Lancer le processus du client (la file sera mise à jour dans _customer_process)
            env.process(self._customer_process(env, customer))
            
            # Enregistrer le client
            self.customers.append(customer)
    
    def run(self, 
            simulation_time: float = None,
            warmup_time: float = None) -> Dict[str, Any]:
        """
        Exécute la simulation
        
        Args:
            simulation_time: Temps total de simulation
            warmup_time: Temps de warm-up à ignorer
        
        Returns:
            Dictionnaire avec les statistiques de la simulation
        """
        # Utiliser les valeurs par défaut de config si non spécifiées
        simulation_time = simulation_time or config.SIMULATION_TIME
        warmup_time = warmup_time or config.WARMUP_TIME
        
        # Réinitialiser les statistiques
        self.customers = []
        self.blocked_customers = 0
        self.total_arrivals = 0
        self.current_queue_length = 0
        self.current_system_length = 0
        self.queue_length_history = []
        self.system_length_history = []
        
        # Initialiser l'environnement SimPy
        if self.seed is not None:
            np.random.seed(self.seed)
        
        env = simpy.Environment()
        self.server_resource = simpy.Resource(env, capacity=self.num_servers)
        
        # Lancer le processus d'arrivée
        env.process(self._arrival_process(env))
        
        # Exécuter la simulation
        env.run(until=simulation_time)
        
        # Filtrer les clients après le warm-up
        customers_after_warmup = [
            c for c in self.customers 
            if c.arrival_time >= warmup_time
        ]
        
        # Calculer les métriques
        if customers_after_warmup:
            waiting_times = [c.waiting_time for c in customers_after_warmup if c.service_start_time is not None]
            service_times = [c.service_time for c in customers_after_warmup if c.service_end_time is not None]
            times_in_system = [c.time_in_system for c in customers_after_warmup if c.service_end_time is not None]
        else:
            waiting_times = []
            service_times = []
            times_in_system = []
        
        # Calculer les métriques moyennes
        results = {
            'total_arrivals': self.total_arrivals,
            'total_served': len([c for c in customers_after_warmup if c.service_end_time is not None]),
            'blocked_customers': self.blocked_customers,
            'blocking_rate': self.blocked_customers / max(1, self.total_arrivals),
            'waiting_times': waiting_times,
            'service_times': service_times,
            'times_in_system': times_in_system,
            'mean_waiting_time': np.mean(waiting_times) if waiting_times else 0.0,
            'mean_service_time': np.mean(service_times) if service_times else 0.0,
            'mean_time_in_system': np.mean(times_in_system) if times_in_system else 0.0,
            'queue_length_history': self.queue_length_history,
            'system_length_history': self.system_length_history,
            'simulation_time': simulation_time,
            'warmup_time': warmup_time
        }
        
        return results
    
    def get_average_queue_length(self) -> float:
        """
        Calcule la longueur moyenne de la file d'attente
        
        Returns:
            Longueur moyenne de la file
        """
        if not self.queue_length_history:
            return 0.0
        
        # Calculer l'aire sous la courbe
        total_area = 0.0
        for i in range(len(self.queue_length_history) - 1):
            t1, l1 = self.queue_length_history[i]
            t2, l2 = self.queue_length_history[i + 1]
            total_area += l1 * (t2 - t1)
        
        if self.queue_length_history:
            total_time = self.queue_length_history[-1][0] - self.queue_length_history[0][0]
            return total_area / total_time if total_time > 0 else 0.0
        
        return 0.0
    
    def get_average_system_length(self) -> float:
        """
        Calcule le nombre moyen de clients dans le système
        
        Returns:
            Nombre moyen de clients dans le système
        """
        if not self.system_length_history:
            return 0.0
        
        # Calculer l'aire sous la courbe
        total_area = 0.0
        for i in range(len(self.system_length_history) - 1):
            t1, l1 = self.system_length_history[i]
            t2, l2 = self.system_length_history[i + 1]
            total_area += l1 * (t2 - t1)
        
        if self.system_length_history:
            total_time = self.system_length_history[-1][0] - self.system_length_history[0][0]
            return total_area / total_time if total_time > 0 else 0.0
        
        return 0.0

