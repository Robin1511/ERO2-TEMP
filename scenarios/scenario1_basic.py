"""
Scénario 1 : Système simple M/M/1
Analyse théorique complète avec simulation et validation
"""

import sys
from pathlib import Path

# Ajouter le répertoire src au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.mm1 import MM1Model
from src.simulation import QueueSimulator
from src.analysis import MetricsCalculator, StabilityAnalyzer, BenchmarkRunner
from src.visualization import PlotGenerator, ReportGenerator
from src.utils import DistributionGenerator, DataExporter
import config
import numpy as np


def run_scenario1():
    """
    Exécute le scénario 1 : Système M/M/1
    """
    print("=" * 80)
    print("SCÉNARIO 1 : Système M/M/1")
    print("=" * 80)
    
    # Paramètres du scénario
    lambda_arrival = 0.5  # Taux d'arrivée
    mu_service = 1.0      # Taux de service
    
    print(f"\nParamètres:")
    print(f"  - Taux d'arrivée (λ): {lambda_arrival}")
    print(f"  - Taux de service (μ): {mu_service}")
    
    # 1. Analyse théorique
    print("\n" + "-" * 80)
    print("1. ANALYSE THÉORIQUE")
    print("-" * 80)
    
    try:
        mm1_model = MM1Model(lambda_arrival, mu_service)
        theory_metrics = mm1_model.get_all_metrics()
        
        print(f"\nMétriques théoriques:")
        print(f"  - Taux d'utilisation (ρ): {theory_metrics['rho']:.4f}")
        print(f"  - Système stable: {theory_metrics['is_stable']}")
        print(f"  - Nombre moyen de clients dans le système (L): {theory_metrics['L']:.4f}")
        print(f"  - Nombre moyen de clients en file (Lq): {theory_metrics['Lq']:.4f}")
        print(f"  - Temps de séjour moyen (W): {theory_metrics['W']:.4f}")
        print(f"  - Temps d'attente moyen (Wq): {theory_metrics['Wq']:.4f}")
        print(f"  - Probabilité d'attente: {theory_metrics['P_waiting']:.4f}")
        
    except ValueError as e:
        print(f"ERREUR: {e}")
        return
    
    # 2. Analyse de stabilité
    print("\n" + "-" * 80)
    print("2. ANALYSE DE STABILITÉ")
    print("-" * 80)
    
    stability = StabilityAnalyzer.check_stability_condition(lambda_arrival, mu_service)
    print(f"\nAnalyse de stabilité:")
    print(f"  - ρ = {stability['rho']:.4f}")
    print(f"  - Système stable: {stability['is_stable']}")
    print(f"  - Marge de stabilité: {stability['stability_margin']:.4f}")
    
    # Analyse de sensibilité
    lambda_range = np.linspace(0.1, 0.9, 20)
    sensitivity = StabilityAnalyzer.analyze_sensitivity(
        lambda_range.tolist(),
        mu_service,
        num_servers=1
    )
    
    # 3. Simulation
    print("\n" + "-" * 80)
    print("3. SIMULATION")
    print("-" * 80)
    
    # Créer le générateur de distributions
    dist_gen = DistributionGenerator(seed=config.RANDOM_SEED)
    
    # Créer le simulateur
    def create_simulator():
        return QueueSimulator(
            lambda_arrival=lambda_arrival,
            service_distribution=lambda: dist_gen.exponential(mu_service),
            num_servers=1,
            seed=None  # Seed sera défini dans le benchmark
        )
    
    # Benchmark avec plusieurs runs
    benchmark_runner = BenchmarkRunner(
        simulator_factory=create_simulator,
        theory_model=mm1_model
    )
    
    print(f"\nExécution de {config.NUM_RUNS} simulations...")
    benchmark_results = benchmark_runner.run_full_benchmark(
        num_runs=config.NUM_RUNS,
        simulation_time=config.SIMULATION_TIME,
        warmup_time=config.WARMUP_TIME
    )
    
    aggregated = benchmark_results['statistics']
    comparison = benchmark_results['theory_comparison']
    
    print(f"\nMétriques simulées (moyenne sur {config.NUM_RUNS} runs):")
    print(f"  - Nombre moyen de clients dans le système: {aggregated.get('mean_system_length_mean', 0):.4f} ± {aggregated.get('mean_system_length_std', 0):.4f}")
    print(f"  - Nombre moyen de clients en file: {aggregated.get('mean_queue_length_mean', 0):.4f} ± {aggregated.get('mean_queue_length_std', 0):.4f}")
    print(f"  - Temps de séjour moyen: {aggregated.get('mean_time_in_system_mean', 0):.4f} ± {aggregated.get('mean_time_in_system_std', 0):.4f}")
    print(f"  - Temps d'attente moyen: {aggregated.get('mean_waiting_time_mean', 0):.4f} ± {aggregated.get('mean_waiting_time_std', 0):.4f}")
    
    if comparison:
        print(f"\nComparaison avec la théorie:")
        for key in ['L_ratio', 'Lq_ratio', 'W_ratio', 'Wq_ratio']:
            if key in comparison:
                print(f"  - {key}: {comparison[key]:.4f}")
    
    # 4. Visualisations
    print("\n" + "-" * 80)
    print("4. GÉNÉRATION DES VISUALISATIONS")
    print("-" * 80)
    
    # Prendre un résultat de simulation pour les graphiques
    sample_result = benchmark_results['simulation_results'][0]
    
    # Graphique d'évolution de la file
    PlotGenerator.plot_queue_length_over_time(
        sample_result.get('queue_length_history', []),
        title="Scénario 1 - Évolution de la longueur de file",
        save_path=f"{config.REPORTS_DIR}/scenario1_queue_length.png"
    )
    
    # Distribution des temps d'attente
    PlotGenerator.plot_waiting_time_distribution(
        sample_result.get('waiting_times', []),
        title="Scénario 1 - Distribution des temps d'attente",
        save_path=f"{config.REPORTS_DIR}/scenario1_waiting_time_dist.png"
    )
    
    # Comparaison théorie vs simulation
    sim_metrics = MetricsCalculator.calculate_all_metrics(sample_result)
    PlotGenerator.plot_theory_vs_simulation(
        theory_metrics,
        sim_metrics,
        title="Scénario 1 - Comparaison Théorie vs Simulation",
        save_path=f"{config.REPORTS_DIR}/scenario1_theory_vs_sim.png"
    )
    
    # Analyse de sensibilité
    PlotGenerator.plot_sensitivity_analysis(
        sensitivity,
        metric_name="L",
        title="Scénario 1 - Analyse de sensibilité (L en fonction de λ)",
        save_path=f"{config.REPORTS_DIR}/scenario1_sensitivity.png"
    )
    
    # 5. Export des résultats
    print("\n" + "-" * 80)
    print("5. EXPORT DES RÉSULTATS")
    print("-" * 80)
    
    exporter = DataExporter()
    
    # Exporter les métriques
    export_data = {
        'theory_metrics': theory_metrics,
        'aggregated_metrics': aggregated,
        'comparison': comparison
    }
    exporter.export_to_json(export_data, "scenario1_results")
    
    # Exporter les résultats bruts du benchmark
    exporter.export_benchmark_results(
        benchmark_results['simulation_results'],
        "scenario1"
    )
    
    print(f"\nRésultats exportés dans {config.RESULTS_DIR}/")
    
    # 6. Génération du rapport
    print("\n" + "-" * 80)
    print("6. GÉNÉRATION DU RAPPORT")
    print("-" * 80)
    
    report_gen = ReportGenerator()
    
    plots_data = [
        {
            'type': 'queue_length',
            'data': sample_result.get('queue_length_history', []),
            'title': 'Évolution de la longueur de file'
        },
        {
            'type': 'waiting_time_dist',
            'data': sample_result.get('waiting_times', []),
            'title': 'Distribution des temps d\'attente'
        },
        {
            'type': 'theory_vs_sim',
            'theory': theory_metrics,
            'simulation': sim_metrics,
            'title': 'Comparaison Théorie vs Simulation'
        }
    ]
    
    pdf_path = report_gen.generate_pdf_report(
        scenario_name="scenario1",
        theory_metrics=theory_metrics,
        simulation_results=sample_result,
        aggregated_metrics=aggregated,
        comparison=comparison,
        plots=plots_data
    )
    
    html_path = report_gen.generate_html_report(
        scenario_name="scenario1",
        theory_metrics=theory_metrics,
        simulation_results=sample_result,
        aggregated_metrics=aggregated,
        comparison=comparison
    )
    
    print(f"\nRapports générés:")
    print(f"  - PDF: {pdf_path}")
    print(f"  - HTML: {html_path}")
    
    # 7. Synthèse et recommandations
    print("\n" + "=" * 80)
    print("SYNTHÈSE ET RECOMMANDATIONS")
    print("=" * 80)
    
    print(f"\nPour λ = {lambda_arrival} et μ = {mu_service}:")
    print(f"  - Le système est {'stable' if stability['is_stable'] else 'instable'}")
    print(f"  - Taux d'utilisation: {theory_metrics['rho']:.1%}")
    print(f"  - Temps d'attente moyen: {theory_metrics['Wq']:.4f} unités de temps")
    
    print(f"\nRecommandations:")
    if theory_metrics['rho'] < 0.7:
        print(f"  - Le système est sous-utilisé (ρ = {theory_metrics['rho']:.2f})")
        print(f"  - On peut augmenter le taux d'arrivée jusqu'à ~0.7 pour optimiser")
    elif theory_metrics['rho'] < 0.9:
        print(f"  - Le système est bien dimensionné (ρ = {theory_metrics['rho']:.2f})")
        print(f"  - Bon équilibre entre utilisation et temps d'attente")
    else:
        print(f"  - Le système est proche de la saturation (ρ = {theory_metrics['rho']:.2f})")
        print(f"  - Risque élevé de temps d'attente longs")
        print(f"  - Recommandation: augmenter μ ou réduire λ")
    
    print(f"\nRisques côté expérience utilisateur:")
    p99_waiting = mm1_model.get_percentile_waiting_time(0.99)
    print(f"  - 99% des clients attendent moins de {p99_waiting:.4f} unités de temps")
    print(f"  - Probabilité d'attente: {theory_metrics['P_waiting']:.1%}")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    run_scenario1()

