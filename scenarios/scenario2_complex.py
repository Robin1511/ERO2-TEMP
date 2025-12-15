"""
Scénario 2 : Système multi-serveurs M/M/c
Analyse de l'impact du nombre de serveurs et optimisation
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


def run_scenario2():
    """
    Exécute le scénario 2 : Système M/M/c
    """
    print("=" * 80)
    print("SCÉNARIO 2 : Système M/M/c (Multi-serveurs)")
    print("=" * 80)
    
    # Paramètres du scénario
    lambda_arrival = 2.0  # Taux d'arrivée plus élevé
    mu_service = 1.0      # Taux de service par serveur
    c_values = [1, 2, 3, 4, 5]  # Différents nombres de serveurs à tester
    
    print(f"\nParamètres:")
    print(f"  - Taux d'arrivée (λ): {lambda_arrival}")
    print(f"  - Taux de service par serveur (μ): {mu_service}")
    print(f"  - Nombre de serveurs à tester: {c_values}")
    
    # 1. Analyse théorique pour différents nombres de serveurs
    print("\n" + "-" * 80)
    print("1. ANALYSE THÉORIQUE - COMPARAISON DES CONFIGURATIONS")
    print("-" * 80)
    
    models = {}
    theory_results = {}
    
    for c in c_values:
        try:
            mmc_model = MMCModel(lambda_arrival, mu_service, c)
            models[c] = mmc_model
            theory_results[c] = mmc_model.get_all_metrics()
            
            print(f"\nConfiguration avec {c} serveur(s):")
            print(f"  - ρ = {theory_results[c]['rho']:.4f}")
            print(f"  - Stable: {theory_results[c]['is_stable']}")
            print(f"  - L = {theory_results[c]['L']:.4f}")
            print(f"  - Lq = {theory_results[c]['Lq']:.4f}")
            print(f"  - W = {theory_results[c]['W']:.4f}")
            print(f"  - Wq = {theory_results[c]['Wq']:.4f}")
            print(f"  - P(attente) = {theory_results[c]['P_waiting']:.4f}")
            
        except ValueError as e:
            print(f"\nConfiguration avec {c} serveur(s): ERREUR - {e}")
    
    # 2. Optimisation du nombre de serveurs
    print("\n" + "-" * 80)
    print("2. OPTIMISATION DU NOMBRE DE SERVEURS")
    print("-" * 80)
    
    # Utiliser le modèle avec c=3 comme référence pour l'optimisation
    if 3 in models:
        optimization = models[3].optimize_servers(
            cost_per_server=10.0,
            cost_per_waiting_time=1.0
        )
        
        print(f"\nOptimisation (coût serveur=10, coût attente=1):")
        print(f"  - Nombre optimal de serveurs: {optimization['optimal_c']}")
        print(f"  - Coût minimal: {optimization['min_cost']:.4f}")
        print(f"  - Configuration actuelle (c=3): {optimization['current_c']}")
    
    # 3. Simulation pour différentes configurations
    print("\n" + "-" * 80)
    print("3. SIMULATION - COMPARAISON DES CONFIGURATIONS")
    print("-" * 80)
    
    dist_gen = DistributionGenerator(seed=config.RANDOM_SEED)
    simulation_results_all = {}
    
    for c in c_values:
        if c not in models:
            continue
        
        print(f"\nSimulation avec {c} serveur(s)...")
        
        def create_simulator():
            return QueueSimulator(
                lambda_arrival=lambda_arrival,
                service_distribution=lambda: dist_gen.exponential(mu_service),
                num_servers=c,
                seed=None
            )
        
        benchmark_runner = BenchmarkRunner(
            simulator_factory=create_simulator,
            theory_model=models[c]
        )
        
        benchmark_results = benchmark_runner.run_full_benchmark(
            num_runs=config.NUM_RUNS,
            simulation_time=config.SIMULATION_TIME,
            warmup_time=config.WARMUP_TIME
        )
        
        simulation_results_all[c] = {
            'aggregated': benchmark_results['statistics'],
            'comparison': benchmark_results['theory_comparison'],
            'sample': benchmark_results['simulation_results'][0]
        }
        
        aggregated = benchmark_results['statistics']
        print(f"  - L simulé: {aggregated.get('mean_system_length_mean', 0):.4f} ± {aggregated.get('mean_system_length_std', 0):.4f}")
        print(f"  - W simulé: {aggregated.get('mean_time_in_system_mean', 0):.4f} ± {aggregated.get('mean_time_in_system_std', 0):.4f}")
    
    # 4. Analyse comparative
    print("\n" + "-" * 80)
    print("4. ANALYSE COMPARATIVE")
    print("-" * 80)
    
    print("\nComparaison des configurations:")
    print(f"{'c':<5} {'ρ':<10} {'L':<12} {'W':<12} {'P(attente)':<15} {'Coût estimé':<15}")
    print("-" * 80)
    
    for c in c_values:
        if c in theory_results:
            tr = theory_results[c]
            # Coût estimé = c * 10 + Wq * λ * 1
            estimated_cost = c * 10 + tr['Wq'] * lambda_arrival * 1
            print(f"{c:<5} {tr['rho']:<10.4f} {tr['L']:<12.4f} {tr['W']:<12.4f} {tr['P_waiting']:<15.4f} {estimated_cost:<15.4f}")
    
    # 5. Visualisations
    print("\n" + "-" * 80)
    print("5. GÉNÉRATION DES VISUALISATIONS")
    print("-" * 80)
    
    # Graphique comparatif des métriques selon le nombre de serveurs
    c_stable = [c for c in c_values if c in theory_results and theory_results[c]['is_stable']]
    L_values = [theory_results[c]['L'] for c in c_stable]
    W_values = [theory_results[c]['W'] for c in c_stable]
    
    plt.figure(figsize=config.FIGURE_SIZE)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    ax1.plot(c_stable, L_values, 'o-', linewidth=2, markersize=8)
    ax1.set_xlabel('Nombre de serveurs (c)')
    ax1.set_ylabel('Nombre moyen de clients (L)')
    ax1.set_title('L en fonction du nombre de serveurs')
    ax1.grid(True, alpha=0.3)
    
    ax2.plot(c_stable, W_values, 'o-', linewidth=2, markersize=8, color='orange')
    ax2.set_xlabel('Nombre de serveurs (c)')
    ax2.set_ylabel('Temps de séjour moyen (W)')
    ax2.set_title('W en fonction du nombre de serveurs')
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(f"{config.REPORTS_DIR}/scenario2_comparison.png", dpi=config.DPI, bbox_inches='tight')
    plt.close()
    
    # Graphique pour une configuration spécifique (c=3)
    if 3 in simulation_results_all:
        sample_result = simulation_results_all[3]['sample']
        
        PlotGenerator.plot_queue_length_over_time(
            sample_result.get('queue_length_history', []),
            title="Scénario 2 (c=3) - Évolution de la longueur de file",
            save_path=f"{config.REPORTS_DIR}/scenario2_queue_length.png"
        )
        
        PlotGenerator.plot_waiting_time_distribution(
            sample_result.get('waiting_times', []),
            title="Scénario 2 (c=3) - Distribution des temps d'attente",
            save_path=f"{config.REPORTS_DIR}/scenario2_waiting_time_dist.png"
        )
    
    # 6. Export des résultats
    print("\n" + "-" * 80)
    print("6. EXPORT DES RÉSULTATS")
    print("-" * 80)
    
    exporter = DataExporter()
    
    export_data = {
        'theory_results': {str(c): theory_results[c] for c in c_values if c in theory_results},
        'simulation_results': {
            str(c): {
                'aggregated': sim_res['aggregated'],
                'comparison': sim_res['comparison']
            }
            for c, sim_res in simulation_results_all.items()
        }
    }
    
    exporter.export_to_json(export_data, "scenario2_results")
    print(f"Résultats exportés dans {config.RESULTS_DIR}/")
    
    # 7. Synthèse et recommandations
    print("\n" + "=" * 80)
    print("SYNTHÈSE ET RECOMMANDATIONS")
    print("=" * 80)
    
    print(f"\nPour λ = {lambda_arrival} et μ = {mu_service}:")
    
    # Trouver la meilleure configuration
    best_c = None
    best_score = float('inf')
    
    for c in c_values:
        if c in theory_results and theory_results[c]['is_stable']:
            # Score = coût serveurs + coût attente
            score = c * 10 + theory_results[c]['Wq'] * lambda_arrival * 1
            if score < best_score:
                best_score = score
                best_c = c
    
    if best_c:
        print(f"\nConfiguration recommandée: {best_c} serveur(s)")
        print(f"  - Taux d'utilisation: {theory_results[best_c]['rho']:.1%}")
        print(f"  - Temps d'attente moyen: {theory_results[best_c]['Wq']:.4f}")
        print(f"  - Probabilité d'attente: {theory_results[best_c]['P_waiting']:.1%}")
        print(f"  - Score (coût): {best_score:.2f}")
    
    print(f"\nAnalyse des risques:")
    for c in [2, 3, 4]:
        if c in theory_results:
            tr = theory_results[c]
            print(f"\n  Avec {c} serveur(s):")
            print(f"    - Temps d'attente moyen: {tr['Wq']:.4f}")
            print(f"    - Probabilité d'attente: {tr['P_waiting']:.1%}")
            if tr['Wq'] > 1.0:
                print(f"    ⚠️  Risque: temps d'attente élevé")
            if tr['P_waiting'] > 0.5:
                print(f"    ⚠️  Risque: plus de 50% des clients attendent")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    run_scenario2()

