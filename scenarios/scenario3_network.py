"""
Scénario 3 : Système complexe - M/G/1 avec différentes distributions de service
Analyse des comportements pathologiques
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.mg1 import MG1Model
from src.models.mm1 import MM1Model
from src.simulation import QueueSimulator
from src.analysis import MetricsCalculator, StabilityAnalyzer, BenchmarkRunner
from src.visualization import PlotGenerator, ReportGenerator
from src.utils import DistributionGenerator, DataExporter
import config
import numpy as np
import matplotlib.pyplot as plt


def run_scenario3():
    """
    Exécute le scénario 3 : Système M/G/1 avec différentes distributions
    """
    print("=" * 80)
    print("SCÉNARIO 3 : Système M/G/1 (Service général)")
    print("=" * 80)
    
    # Paramètres du scénario
    lambda_arrival = 0.5
    mean_service_time = 1.0
    
    # Différentes distributions de service à tester
    distributions = [
        {
            'name': 'Exponentielle',
            'distribution': 'exponential',
            'variance': None,
            'generator': lambda dist_gen: lambda: dist_gen.exponential(1.0 / mean_service_time)
        },
        {
            'name': 'Déterministe',
            'distribution': 'deterministic',
            'variance': 0.0,
            'generator': lambda dist_gen: lambda: mean_service_time
        },
        {
            'name': 'Erlang (k=2)',
            'distribution': 'erlang',
            'variance': None,
            'generator': lambda dist_gen: lambda: dist_gen.erlang(2, 2.0 / mean_service_time)
        },
        {
            'name': 'Uniforme',
            'distribution': 'uniform',
            'variance': (mean_service_time * 2) ** 2 / 12,  # Var(U[a,b]) = (b-a)²/12
            'generator': lambda dist_gen: lambda: dist_gen.uniform(0, mean_service_time * 2)
        }
    ]
    
    print(f"\nParamètres:")
    print(f"  - Taux d'arrivée (λ): {lambda_arrival}")
    print(f"  - Temps de service moyen: {mean_service_time}")
    print(f"  - Distributions à tester: {[d['name'] for d in distributions]}")
    
    # 1. Analyse théorique pour chaque distribution
    print("\n" + "-" * 80)
    print("1. ANALYSE THÉORIQUE - COMPARAISON DES DISTRIBUTIONS")
    print("-" * 80)
    
    models = {}
    theory_results = {}
    
    for dist_config in distributions:
        name = dist_config['name']
        try:
            mg1_model = MG1Model(
                lambda_arrival,
                mean_service_time,
                variance_service_time=dist_config['variance'],
                service_distribution=dist_config['distribution']
            )
            models[name] = mg1_model
            theory_results[name] = mg1_model.get_all_metrics()
            
            # Comparaison avec M/M/1
            mm1_model = MM1Model(lambda_arrival, 1.0 / mean_service_time)
            comparison = mg1_model.compare_with_mm1()
            
            print(f"\n{name}:")
            print(f"  - ρ = {theory_results[name]['rho']:.4f}")
            print(f"  - L = {theory_results[name]['L']:.4f}")
            print(f"  - Lq = {theory_results[name]['Lq']:.4f}")
            print(f"  - W = {theory_results[name]['W']:.4f}")
            print(f"  - Wq = {theory_results[name]['Wq']:.4f}")
            print(f"  - C² = {theory_results[name]['coefficient_of_variation_squared']:.4f}")
            print(f"  - Ratio Lq vs M/M/1: {comparison['Lq_ratio']:.4f}")
            
        except ValueError as e:
            print(f"\n{name}: ERREUR - {e}")
    
    # 2. Simulation pour chaque distribution
    print("\n" + "-" * 80)
    print("2. SIMULATION - COMPARAISON DES DISTRIBUTIONS")
    print("-" * 80)
    
    dist_gen = DistributionGenerator(seed=config.RANDOM_SEED)
    simulation_results_all = {}
    
    for dist_config in distributions:
        name = dist_config['name']
        if name not in models:
            continue
        
        print(f"\nSimulation avec distribution {name}...")
        
        service_generator = dist_config['generator'](dist_gen)
        
        def create_simulator():
            return QueueSimulator(
                lambda_arrival=lambda_arrival,
                service_distribution=service_generator,
                num_servers=1,
                seed=None
            )
        
        benchmark_runner = BenchmarkRunner(
            simulator_factory=create_simulator,
            theory_model=models[name]
        )
        
        benchmark_results = benchmark_runner.run_full_benchmark(
            num_runs=config.NUM_RUNS,
            simulation_time=config.SIMULATION_TIME,
            warmup_time=config.WARMUP_TIME
        )
        
        simulation_results_all[name] = {
            'aggregated': benchmark_results['statistics'],
            'comparison': benchmark_results['theory_comparison'],
            'sample': benchmark_results['simulation_results'][0]
        }
        
        aggregated = benchmark_results['statistics']
        print(f"  - L simulé: {aggregated.get('mean_system_length_mean', 0):.4f} ± {aggregated.get('mean_system_length_std', 0):.4f}")
        print(f"  - W simulé: {aggregated.get('mean_time_in_system_mean', 0):.4f} ± {aggregated.get('mean_time_in_system_std', 0):.4f}")
    
    # 3. Analyse comparative
    print("\n" + "-" * 80)
    print("3. ANALYSE COMPARATIVE")
    print("-" * 80)
    
    print("\nComparaison des distributions:")
    print(f"{'Distribution':<20} {'C²':<10} {'Lq':<12} {'Wq':<12} {'Ratio Lq/MM1':<15}")
    print("-" * 80)
    
    mm1_model = MM1Model(lambda_arrival, 1.0 / mean_service_time)
    mm1_Lq = mm1_model.get_average_customers_in_queue()
    
    for name in theory_results:
        tr = theory_results[name]
        ratio = tr['Lq'] / mm1_Lq if mm1_Lq > 0 else 0
        print(f"{name:<20} {tr['coefficient_of_variation_squared']:<10.4f} {tr['Lq']:<12.4f} {tr['Wq']:<12.4f} {ratio:<15.4f}")
    
    # 4. Visualisations
    print("\n" + "-" * 80)
    print("4. GÉNÉRATION DES VISUALISATIONS")
    print("-" * 80)
    
    # Graphique comparatif
    dist_names = list(theory_results.keys())
    Lq_values = [theory_results[name]['Lq'] for name in dist_names]
    C2_values = [theory_results[name]['coefficient_of_variation_squared'] for name in dist_names]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    ax1.bar(dist_names, Lq_values, alpha=0.7)
    ax1.set_xlabel('Distribution')
    ax1.set_ylabel('Lq (nombre moyen en file)')
    ax1.set_title('Lq selon la distribution de service')
    ax1.tick_params(axis='x', rotation=45)
    ax1.grid(True, alpha=0.3, axis='y')
    
    ax2.bar(dist_names, C2_values, alpha=0.7, color='orange')
    ax2.set_xlabel('Distribution')
    ax2.set_ylabel('C² (coefficient de variation au carré)')
    ax2.set_title('C² selon la distribution de service')
    ax2.tick_params(axis='x', rotation=45)
    ax2.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(f"{config.REPORTS_DIR}/scenario3_comparison.png", dpi=config.DPI, bbox_inches='tight')
    plt.close()
    
    # Graphiques pour chaque distribution
    for name, sim_res in simulation_results_all.items():
        sample_result = sim_res['sample']
        
        PlotGenerator.plot_waiting_time_distribution(
            sample_result.get('waiting_times', []),
            title=f"Scénario 3 ({name}) - Distribution des temps d'attente",
            save_path=f"{config.REPORTS_DIR}/scenario3_{name.lower().replace(' ', '_')}_waiting.png"
        )
    
    # 5. Export des résultats
    print("\n" + "-" * 80)
    print("5. EXPORT DES RÉSULTATS")
    print("-" * 80)
    
    exporter = DataExporter()
    
    export_data = {
        'theory_results': theory_results,
        'simulation_results': {
            name: {
                'aggregated': sim_res['aggregated'],
                'comparison': sim_res['comparison']
            }
            for name, sim_res in simulation_results_all.items()
        }
    }
    
    exporter.export_to_json(export_data, "scenario3_results")
    print(f"Résultats exportés dans {config.RESULTS_DIR}/")
    
    # 6. Synthèse et analyse des comportements pathologiques
    print("\n" + "=" * 80)
    print("SYNTHÈSE ET ANALYSE DES COMPORTEMENTS PATHOLOGIQUES")
    print("=" * 80)
    
    print(f"\nImpact de la distribution de service sur les performances:")
    
    # Identifier les comportements pathologiques
    worst_Lq = max(theory_results.items(), key=lambda x: x[1]['Lq'])
    best_Lq = min(theory_results.items(), key=lambda x: x[1]['Lq'])
    
    print(f"\n  - Distribution avec le plus grand Lq: {worst_Lq[0]} (Lq = {worst_Lq[1]['Lq']:.4f})")
    print(f"  - Distribution avec le plus petit Lq: {best_Lq[0]} (Lq = {best_Lq[1]['Lq']:.4f})")
    
    print(f"\nObservations:")
    print(f"  - La variance du temps de service a un impact significatif sur Lq")
    print(f"  - Formule de Pollaczek-Khintchine: Lq = (ρ²(1+C²)) / (2(1-ρ))")
    print(f"  - Plus C² est grand, plus Lq est grand")
    
    # Comparaison avec M/M/1
    for name in theory_results:
        tr = theory_results[name]
        comparison = models[name].compare_with_mm1()
        print(f"\n  {name}:")
        print(f"    - Ratio Lq/M/M/1: {comparison['Lq_ratio']:.4f}")
        if comparison['Lq_ratio'] > 1.5:
            print(f"    ⚠️  Comportement pathologique: Lq significativement plus élevé que M/M/1")
        elif comparison['Lq_ratio'] < 0.5:
            print(f"    ✓ Comportement favorable: Lq significativement plus faible que M/M/1")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    run_scenario3()

