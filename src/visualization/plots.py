"""
Génération de graphiques pour visualiser les résultats
"""

import sys
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path

# Ajouter le répertoire racine au path pour importer config
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
import config

# Configuration du style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = config.FIGURE_SIZE
plt.rcParams['figure.dpi'] = config.DPI


class PlotGenerator:
    """
    Génère des graphiques pour l'analyse des systèmes d'attente
    """
    
    @staticmethod
    def plot_queue_length_over_time(queue_length_history: List[Tuple[float, int]],
                                   title: str = "Évolution de la longueur de file",
                                   save_path: Optional[str] = None,
                                   show: bool = False,
                                   return_figure: bool = False):
        """
        Trace l'évolution de la longueur de file dans le temps
        
        Args:
            queue_length_history: Liste de tuples (temps, longueur)
            title: Titre du graphique
            save_path: Chemin pour sauvegarder (optionnel, généré automatiquement si None)
            show: Si True, affiche le graphique (défaut: False)
            return_figure: Si True, retourne la figure au lieu de la fermer (défaut: False)
        
        Returns:
            Figure matplotlib si return_figure=True, None sinon
        """
        if not queue_length_history:
            return None
        
        times, lengths = zip(*queue_length_history)
        
        fig = plt.figure(figsize=config.FIGURE_SIZE)
        plt.plot(times, lengths, linewidth=0.5, alpha=0.7)
        plt.xlabel('Temps')
        plt.ylabel('Longueur de la file')
        plt.title(title)
        plt.grid(True, alpha=0.3)
        
        # Générer un nom de fichier automatique si non fourni et si on ne retourne pas la figure
        if save_path is None and not return_figure:
            plots_dir = Path(config.REPORTS_DIR) / "plots"
            plots_dir.mkdir(parents=True, exist_ok=True)
            filename = title.lower().replace(' ', '_').replace("'", "").replace("é", "e")
            save_path = str(plots_dir / f"{filename}.png")
        
        if save_path and not return_figure:
            plt.savefig(save_path, dpi=config.DPI, bbox_inches='tight')
        
        if show:
            plt.show()
        
        if return_figure:
            return fig
        else:
            plt.close()
            return None
    
    @staticmethod
    def plot_waiting_time_distribution(waiting_times: List[float],
                                     title: str = "Distribution des temps d'attente",
                                     save_path: Optional[str] = None,
                                     show: bool = False,
                                     return_figure: bool = False):
        """
        Trace la distribution des temps d'attente
        
        Args:
            waiting_times: Liste des temps d'attente
            title: Titre du graphique
            save_path: Chemin pour sauvegarder (optionnel, généré automatiquement si None)
            show: Si True, affiche le graphique (défaut: False)
            return_figure: Si True, retourne la figure au lieu de la fermer (défaut: False)
        
        Returns:
            Figure matplotlib si return_figure=True, None sinon
        """
        if not waiting_times:
            return None
        
        fig = plt.figure(figsize=config.FIGURE_SIZE)
        
        # Histogramme
        plt.hist(waiting_times, bins=50, density=True, alpha=0.7, label='Données')
        
        # Ligne de densité
        sns.kdeplot(waiting_times, color='red', linewidth=2, label='Densité estimée')
        
        plt.xlabel('Temps d\'attente')
        plt.ylabel('Densité')
        plt.title(title)
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Générer un nom de fichier automatique si non fourni et si on ne retourne pas la figure
        if save_path is None and not return_figure:
            plots_dir = Path(config.REPORTS_DIR) / "plots"
            plots_dir.mkdir(parents=True, exist_ok=True)
            filename = title.lower().replace(' ', '_').replace("'", "").replace("é", "e")
            save_path = str(plots_dir / f"{filename}.png")
        
        if save_path and not return_figure:
            plt.savefig(save_path, dpi=config.DPI, bbox_inches='tight')
        
        if show:
            plt.show()
        
        if return_figure:
            return fig
        else:
            plt.close()
            return None
    
    @staticmethod
    def plot_theory_vs_simulation(theory_values: Dict[str, float],
                                 simulation_values: Dict[str, float],
                                 title: str = "Comparaison Théorie vs Simulation",
                                 save_path: Optional[str] = None,
                                 show: bool = False,
                                 return_figure: bool = False):
        """
        Compare les valeurs théoriques et simulées
        
        Args:
            theory_values: Dictionnaire avec les valeurs théoriques
            simulation_values: Dictionnaire avec les valeurs simulées
            title: Titre du graphique
            save_path: Chemin pour sauvegarder (optionnel, généré automatiquement si None)
            show: Si True, affiche le graphique (défaut: False)
            return_figure: Si True, retourne la figure au lieu de la fermer (défaut: False)
        
        Returns:
            Figure matplotlib si return_figure=True, None sinon
        """
        # Mapper les clés communes
        metric_mapping = {
            'L': ('L', 'mean_system_length'),
            'Lq': ('Lq', 'mean_queue_length'),
            'W': ('W', 'mean_time_in_system'),
            'Wq': ('Wq', 'mean_waiting_time')
        }
        
        metrics = []
        theory_vals = []
        sim_vals = []
        
        for theory_key, (theory_label, sim_key) in metric_mapping.items():
            if theory_key in theory_values and sim_key in simulation_values:
                metrics.append(theory_label)
                theory_vals.append(theory_values[theory_key])
                sim_vals.append(simulation_values[sim_key])
        
        if not metrics:
            return None
        
        x = np.arange(len(metrics))
        width = 0.35
        
        fig = plt.figure(figsize=config.FIGURE_SIZE)
        plt.bar(x - width/2, theory_vals, width, label='Théorie', alpha=0.8)
        plt.bar(x + width/2, sim_vals, width, label='Simulation', alpha=0.8)
        
        plt.xlabel('Métriques')
        plt.ylabel('Valeurs')
        plt.title(title)
        plt.xticks(x, metrics)
        plt.legend()
        plt.grid(True, alpha=0.3, axis='y')
        
        # Générer un nom de fichier automatique si non fourni et si on ne retourne pas la figure
        if save_path is None and not return_figure:
            plots_dir = Path(config.REPORTS_DIR) / "plots"
            plots_dir.mkdir(parents=True, exist_ok=True)
            filename = title.lower().replace(' ', '_').replace("'", "").replace("é", "e")
            save_path = str(plots_dir / f"{filename}.png")
        
        if save_path and not return_figure:
            plt.savefig(save_path, dpi=config.DPI, bbox_inches='tight')
        
        if show:
            plt.show()
        
        if return_figure:
            return fig
        else:
            plt.close()
            return None
    
    @staticmethod
    def plot_sensitivity_analysis(sensitivity_results: Dict[str, Any],
                                 metric_name: str = "L",
                                 title: str = "Analyse de sensibilité",
                                 save_path: Optional[str] = None,
                                 show: bool = False):
        """
        Trace l'analyse de sensibilité
        
        Args:
            sensitivity_results: Résultats de l'analyse de sensibilité
            metric_name: Nom de la métrique à tracer
            title: Titre du graphique
            save_path: Chemin pour sauvegarder (optionnel, généré automatiquement si None)
            show: Si True, affiche le graphique (défaut: False)
        """
        results = sensitivity_results.get('sensitivity_results', [])
        if not results:
            return
        
        lambdas = [r['lambda'] for r in results]
        metric_values = [r['metric_value'] if r['metric_value'] != float('inf') else None 
                        for r in results]
        is_stable = [r['is_stable'] for r in results]
        
        plt.figure(figsize=config.FIGURE_SIZE)
        
        # Tracer les valeurs stables et instables séparément
        stable_lambdas = [l for l, s in zip(lambdas, is_stable) if s]
        stable_values = [v for v, s in zip(metric_values, is_stable) if s and v is not None]
        stable_lambdas = [l for l, v, s in zip(lambdas, metric_values, is_stable) 
                         if s and v is not None]
        
        unstable_lambdas = [l for l, s in zip(lambdas, is_stable) if not s]
        
        if stable_lambdas:
            plt.plot(stable_lambdas, stable_values, 'b-', linewidth=2, label='Stable')
        
        if unstable_lambdas:
            plt.axvline(x=min(unstable_lambdas), color='r', linestyle='--', 
                       linewidth=2, label='Limite de stabilité')
        
        plt.xlabel('Taux d\'arrivée (λ)')
        plt.ylabel(f'Métrique ({metric_name})')
        plt.title(title)
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Générer un nom de fichier automatique si non fourni
        if save_path is None:
            plots_dir = Path(config.REPORTS_DIR) / "plots"
            plots_dir.mkdir(parents=True, exist_ok=True)
            filename = title.lower().replace(' ', '_').replace("'", "").replace("é", "e")
            save_path = str(plots_dir / f"{filename}.png")
        
        plt.savefig(save_path, dpi=config.DPI, bbox_inches='tight')
        
        if show:
            plt.show()
        
        plt.close()
    
    @staticmethod
    def plot_confidence_intervals(aggregated_metrics: Dict[str, float],
                                 metric_names: List[str],
                                 title: str = "Intervalles de confiance",
                                 save_path: Optional[str] = None,
                                 show: bool = False):
        """
        Trace les intervalles de confiance pour plusieurs métriques
        
        Args:
            aggregated_metrics: Métriques agrégées avec intervalles de confiance
            metric_names: Liste des noms de métriques à tracer
            title: Titre du graphique
            save_path: Chemin pour sauvegarder (optionnel, généré automatiquement si None)
            show: Si True, affiche le graphique (défaut: False)
        """
        means = []
        ci_lowers = []
        ci_uppers = []
        labels = []
        
        for metric_name in metric_names:
            mean_key = f'{metric_name}_mean'
            ci_lower_key = f'{metric_name}_ci_lower'
            ci_upper_key = f'{metric_name}_ci_upper'
            
            if mean_key in aggregated_metrics:
                means.append(aggregated_metrics[mean_key])
                ci_lowers.append(aggregated_metrics.get(ci_lower_key, aggregated_metrics[mean_key]))
                ci_uppers.append(aggregated_metrics.get(ci_upper_key, aggregated_metrics[mean_key]))
                labels.append(metric_name)
        
        if not means:
            return
        
        x = np.arange(len(labels))
        errors_lower = [m - cl for m, cl in zip(means, ci_lowers)]
        errors_upper = [cu - m for m, cu in zip(means, ci_uppers)]
        
        plt.figure(figsize=config.FIGURE_SIZE)
        plt.errorbar(x, means, yerr=[errors_lower, errors_upper], 
                    fmt='o', capsize=5, capthick=2, linewidth=2)
        
        plt.xlabel('Métriques')
        plt.ylabel('Valeurs')
        plt.title(title)
        plt.xticks(x, labels, rotation=45, ha='right')
        plt.grid(True, alpha=0.3, axis='y')
        
        # Générer un nom de fichier automatique si non fourni
        if save_path is None:
            plots_dir = Path(config.REPORTS_DIR) / "plots"
            plots_dir.mkdir(parents=True, exist_ok=True)
            filename = title.lower().replace(' ', '_').replace("'", "").replace("é", "e")
            save_path = str(plots_dir / f"{filename}.png")
        
        plt.savefig(save_path, dpi=config.DPI, bbox_inches='tight')
        
        if show:
            plt.show()
        
        plt.close()
    
    @staticmethod
    def plot_heatmap_parameter_impact(results: List[Dict[str, Any]],
                                     param1_name: str,
                                     param2_name: str,
                                     metric_name: str,
                                     title: str = "Impact des paramètres",
                                     save_path: Optional[str] = None,
                                     show: bool = False):
        """
        Crée une heatmap montrant l'impact de deux paramètres sur une métrique
        
        Args:
            results: Liste de résultats avec différents paramètres
            param1_name: Nom du premier paramètre
            param2_name: Nom du second paramètre
            metric_name: Nom de la métrique à visualiser
            title: Titre du graphique
            save_path: Chemin pour sauvegarder (optionnel, généré automatiquement si None)
            show: Si True, affiche le graphique (défaut: False)
        """
        # Extraire les valeurs uniques des paramètres
        param1_values = sorted(set(r.get(param1_name) for r in results))
        param2_values = sorted(set(r.get(param2_name) for r in results))
        
        # Créer la matrice
        matrix = np.zeros((len(param2_values), len(param1_values)))
        
        for result in results:
            p1 = result.get(param1_name)
            p2 = result.get(param2_name)
            metric_value = result.get(metric_name, 0)
            
            if p1 in param1_values and p2 in param2_values:
                i = param2_values.index(p2)
                j = param1_values.index(p1)
                matrix[i, j] = metric_value
        
        plt.figure(figsize=config.FIGURE_SIZE)
        sns.heatmap(matrix, 
                   xticklabels=[f'{v:.2f}' for v in param1_values],
                   yticklabels=[f'{v:.2f}' for v in param2_values],
                   annot=True, fmt='.2f', cmap='viridis')
        
        plt.xlabel(param1_name)
        plt.ylabel(param2_name)
        plt.title(title)
        
        # Générer un nom de fichier automatique si non fourni
        if save_path is None:
            plots_dir = Path(config.REPORTS_DIR) / "plots"
            plots_dir.mkdir(parents=True, exist_ok=True)
            filename = title.lower().replace(' ', '_').replace("'", "").replace("é", "e")
            save_path = str(plots_dir / f"{filename}.png")
        
        plt.savefig(save_path, dpi=config.DPI, bbox_inches='tight')
        
        if show:
            plt.show()
        
        plt.close()

