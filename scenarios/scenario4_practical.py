"""
Scénario 4 : Application pratique - Modélisation d'un centre d'appels
Analyse des risques UX et recommandations opérationnelles
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.mmc import MMCModel
from src.simulation import QueueSimulator
from src.analysis import MetricsCalculator, StabilityAnalyzer, BenchmarkRunner
from src.visualization import PlotGenerator, ReportGenerator
from src.utils import DistributionGenerator, DataExporter
import config
import numpy as np
import matplotlib.pyplot as plt


def run_scenario4():
    """
    Exécute le scénario 4 : Modélisation d'un centre d'appels
    """
    print("=" * 80)
    print("SCÉNARIO 4 : Centre d'appels - Application pratique")
    print("=" * 80)
    
    # Paramètres réalistes pour un centre d'appels
    # Arrivées : moyenne de 30 appels/heure = 0.5 appels/minute
    lambda_arrival = 0.5  # appels par minute
    
    # Service : temps moyen de 3 minutes par appel
    mean_service_time = 3.0  # minutes
    mu_service = 1.0 / mean_service_time  # taux de service
    
    # Différents scénarios de charge
    load_scenarios = [
        {'name': 'Charge normale', 'lambda_multiplier': 1.0},
        {'name': 'Charge élevée', 'lambda_multiplier': 1.5},
        {'name': 'Pic de charge', 'lambda_multiplier': 2.0},
        {'name': 'Charge faible', 'lambda_multiplier': 0.7}
    ]
    
    # Nombre d'agents à tester
    num_agents_options = [2, 3, 4, 5, 6]
    
    print(f"\nParamètres du centre d'appels:")
    print(f"  - Taux d'arrivée de base: {lambda_arrival} appels/minute")
    print(f"  - Temps de service moyen: {mean_service_time} minutes")
    print(f"  - Nombre d'agents à tester: {num_agents_options}")
    print(f"  - Scénarios de charge: {[s['name'] for s in load_scenarios]}")
    
    # 1. Analyse pour chaque scénario de charge
    print("\n" + "=" * 80)
    print("1. ANALYSE PAR SCÉNARIO DE CHARGE")
    print("=" * 80)
    
    all_results = {}
    
    for scenario in load_scenarios:
        scenario_name = scenario['name']
        lambda_scenario = lambda_arrival * scenario['lambda_multiplier']
        
        print(f"\n{'-' * 80}")
        print(f"Scénario: {scenario_name} (λ = {lambda_scenario:.2f} appels/min)")
        print(f"{'-' * 80}")
        
        scenario_results = {}
        
        # Analyser pour chaque nombre d'agents
        for num_agents in num_agents_options:
            try:
                model = MMCModel(lambda_scenario, mu_service, num_agents)
                metrics = model.get_all_metrics()
                
                scenario_results[num_agents] = {
                    'theory': metrics,
                    'lambda': lambda_scenario
                }
                
                print(f"\n  {num_agents} agent(s):")
                print(f"    - ρ = {metrics['rho']:.4f} {'⚠️ INSTABLE' if not metrics['is_stable'] else ''}")
                print(f"    - Temps d'attente moyen: {metrics['Wq']:.2f} min")
                print(f"    - Probabilité d'attente: {metrics['P_waiting']:.1%}")
                
                # Évaluer les risques UX
                if metrics['Wq'] > 5:
                    print(f"    ⚠️  RISQUE ÉLEVÉ: Temps d'attente > 5 min")
                elif metrics['Wq'] > 2:
                    print(f"    ⚠️  RISQUE MODÉRÉ: Temps d'attente > 2 min")
                
            except ValueError as e:
                print(f"  {num_agents} agent(s): ERREUR - {e}")
        
        all_results[scenario_name] = scenario_results
    
    # 2. Simulation pour le scénario de charge normale
    print("\n" + "=" * 80)
    print("2. SIMULATION - CHARGE NORMALE")
    print("=" * 80)
    
    normal_scenario = load_scenarios[0]
    lambda_normal = lambda_arrival * normal_scenario['lambda_multiplier']
    
    dist_gen = DistributionGenerator(seed=config.RANDOM_SEED)
    simulation_results = {}
    
    for num_agents in [3, 4, 5]:  # Tester quelques configurations
        print(f"\nSimulation avec {num_agents} agent(s)...")
        
        def create_simulator():
            return QueueSimulator(
                lambda_arrival=lambda_normal,
                service_distribution=lambda: dist_gen.exponential(mu_service),
                num_servers=num_agents,
                seed=None
            )
        
        if num_agents in all_results[normal_scenario['name']]:
            model = MMCModel(lambda_normal, mu_service, num_agents)
            
            benchmark_runner = BenchmarkRunner(
                simulator_factory=create_simulator,
                theory_model=model
            )
            
            benchmark_results = benchmark_runner.run_full_benchmark(
                num_runs=config.NUM_RUNS,
                simulation_time=config.SIMULATION_TIME,
                warmup_time=config.WARMUP_TIME
            )
            
            simulation_results[num_agents] = {
                'aggregated': benchmark_results['statistics'],
                'comparison': benchmark_results['theory_comparison'],
                'sample': benchmark_results['simulation_results'][0]
            }
    
    # 3. Analyse des risques UX
    print("\n" + "=" * 80)
    print("3. ANALYSE DES RISQUES CÔTÉ EXPÉRIENCE UTILISATEUR")
    print("=" * 80)
    
    print("\nCritères d'évaluation UX:")
    print("  - Excellent: Wq < 1 min, P(attente) < 20%")
    print("  - Bon: Wq < 2 min, P(attente) < 40%")
    print("  - Acceptable: Wq < 5 min, P(attente) < 60%")
    print("  - Mauvais: Wq >= 5 min ou P(attente) >= 60%")
    
    print("\nÉvaluation par scénario:")
    for scenario_name, results in all_results.items():
        print(f"\n  {scenario_name}:")
        for num_agents, data in results.items():
            metrics = data['theory']
            if metrics['is_stable']:
                # Évaluation UX
                if metrics['Wq'] < 1 and metrics['P_waiting'] < 0.2:
                    ux_level = "Excellent"
                elif metrics['Wq'] < 2 and metrics['P_waiting'] < 0.4:
                    ux_level = "Bon"
                elif metrics['Wq'] < 5 and metrics['P_waiting'] < 0.6:
                    ux_level = "Acceptable"
                else:
                    ux_level = "Mauvais"
                
                print(f"    {num_agents} agent(s): {ux_level} (Wq={metrics['Wq']:.2f}min, P={metrics['P_waiting']:.1%})")
    
    # 4. Recommandations opérationnelles
    print("\n" + "=" * 80)
    print("4. RECOMMANDATIONS OPÉRATIONNELLES")
    print("=" * 80)
    
    print("\nRecommandations par scénario de charge:")
    
    for scenario_name, results in all_results.items():
        print(f"\n  {scenario_name}:")
        
        # Trouver la configuration optimale
        valid_configs = [(a, d) for a, d in results.items() 
                        if d['theory']['is_stable']]
        
        if valid_configs:
            # Minimiser le temps d'attente tout en gardant un nombre raisonnable d'agents
            best_config = min(valid_configs, 
                            key=lambda x: (x[1]['theory']['Wq'], x[0]))
            
            num_agents, data = best_config
            metrics = data['theory']
            
            print(f"    Configuration recommandée: {num_agents} agent(s)")
            print(f"      - Temps d'attente moyen: {metrics['Wq']:.2f} min")
            print(f"      - Probabilité d'attente: {metrics['P_waiting']:.1%}")
            print(f"      - Taux d'utilisation: {metrics['rho']:.1%}")
            
            # Recommandations spécifiques
            if scenario_name == 'Pic de charge':
                print(f"    ⚠️  Pour gérer les pics:")
                print(f"      - Considérer un système de callback")
                print(f"      - Augmenter temporairement le nombre d'agents")
                print(f"      - Mettre en place une file prioritaire")
    
    # 5. Visualisations
    print("\n" + "-" * 80)
    print("5. GÉNÉRATION DES VISUALISATIONS")
    print("-" * 80)
    
    # Graphique comparatif des scénarios
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    for idx, (scenario_name, results) in enumerate(all_results.items()):
        ax = axes[idx // 2, idx % 2]
        
        agents = []
        waiting_times = []
        utilization = []
        
        for num_agents, data in sorted(results.items()):
            if data['theory']['is_stable']:
                agents.append(num_agents)
                waiting_times.append(data['theory']['Wq'])
                utilization.append(data['theory']['rho'])
        
        if agents:
            ax2 = ax.twinx()
            line1 = ax.plot(agents, waiting_times, 'o-', color='blue', linewidth=2, label='Temps d\'attente')
            line2 = ax2.plot(agents, utilization, 's-', color='red', linewidth=2, label='Utilisation')
            
            ax.set_xlabel('Nombre d\'agents')
            ax.set_ylabel('Temps d\'attente moyen (min)', color='blue')
            ax2.set_ylabel('Taux d\'utilisation', color='red')
            ax.set_title(scenario_name)
            ax.grid(True, alpha=0.3)
            
            # Légende combinée
            lines = line1 + line2
            labels = [l.get_label() for l in lines]
            ax.legend(lines, labels, loc='upper left')
    
    plt.tight_layout()
    plt.savefig(f"{config.REPORTS_DIR}/scenario4_comparison.png", dpi=config.DPI, bbox_inches='tight')
    plt.close()
    
    # 6. Export des résultats
    print("\n" + "-" * 80)
    print("6. EXPORT DES RÉSULTATS")
    print("-" * 80)
    
    exporter = DataExporter()
    
    export_data = {
        'scenarios': {
            name: {
                str(agents): {
                    'theory': data['theory'],
                    'lambda': data['lambda']
                }
                for agents, data in results.items()
            }
            for name, results in all_results.items()
        },
        'simulation_results': {
            str(agents): {
                'aggregated': sim_res['aggregated'],
                'comparison': sim_res['comparison']
            }
            for agents, sim_res in simulation_results.items()
        }
    }
    
    exporter.export_to_json(export_data, "scenario4_results")
    print(f"Résultats exportés dans {config.RESULTS_DIR}/")
    
    # 7. Synthèse finale
    print("\n" + "=" * 80)
    print("SYNTHÈSE FINALE")
    print("=" * 80)
    
    print("\nPoints clés pour la gestion du centre d'appels:")
    print("  1. Dimensionnement:")
    print("     - Charge normale: 4-5 agents recommandés")
    print("     - Pic de charge: 6+ agents ou système de callback")
    
    print("\n  2. Métriques à surveiller:")
    print("     - Temps d'attente moyen (objectif: < 2 min)")
    print("     - Probabilité d'attente (objectif: < 40%)")
    print("     - Taux d'utilisation (optimal: 70-85%)")
    
    print("\n  3. Risques identifiés:")
    print("     - Sous-dimensionnement → temps d'attente élevé → abandon")
    print("     - Sur-dimensionnement → coûts élevés → sous-utilisation")
    
    print("\n  4. Recommandations:")
    print("     - Mettre en place un monitoring en temps réel")
    print("     - Prévoir une capacité flexible pour les pics")
    print("     - Analyser régulièrement les données pour ajuster")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    run_scenario4()

