"""
Génération de rapports d'analyse
"""

import os
import sys
from typing import Dict, List, Any, Optional
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

from .plots import PlotGenerator

# Ajouter le répertoire racine au path pour importer config
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
import config


class ReportGenerator:
    """
    Génère des rapports PDF ou HTML avec les résultats d'analyse
    """
    
    def __init__(self, reports_dir: str = None):
        """
        Initialise le générateur de rapports
        
        Args:
            reports_dir: Répertoire pour sauvegarder les rapports
        """
        self.reports_dir = Path(reports_dir or config.REPORTS_DIR)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_pdf_report(self,
                           scenario_name: str,
                           theory_metrics: Dict[str, float],
                           simulation_results: Dict[str, Any],
                           aggregated_metrics: Dict[str, float],
                           comparison: Optional[Dict[str, Any]] = None,
                           plots: Optional[List[Dict[str, Any]]] = None) -> str:
        """
        Génère un rapport PDF complet
        
        Args:
            scenario_name: Nom du scénario
            theory_metrics: Métriques théoriques
            simulation_results: Résultats de simulation
            aggregated_metrics: Métriques agrégées
            comparison: Comparaison théorie/simulation (optionnel)
            plots: Liste de dictionnaires avec les données pour les graphiques (optionnel)
        
        Returns:
            Chemin du fichier PDF créé
        """
        filepath = self.reports_dir / f"{scenario_name}_report.pdf"
        
        with PdfPages(filepath) as pdf:
            # Page 1: Résumé exécutif
            fig = plt.figure(figsize=(11, 8.5))
            fig.text(0.5, 0.95, f"Rapport d'analyse - {scenario_name}", 
                    ha='center', fontsize=16, fontweight='bold')
            fig.text(0.5, 0.90, "Résumé exécutif", 
                    ha='center', fontsize=14, fontweight='bold')
            
            # Métriques clés
            y_pos = 0.80
            fig.text(0.1, y_pos, "Métriques théoriques:", fontsize=12, fontweight='bold')
            y_pos -= 0.05
            for key, value in list(theory_metrics.items())[:5]:
                fig.text(0.15, y_pos, f"{key}: {value:.4f}", fontsize=10)
                y_pos -= 0.04
            
            y_pos -= 0.05
            fig.text(0.1, y_pos, "Métriques simulées (moyenne):", fontsize=12, fontweight='bold')
            y_pos -= 0.05
            key_metrics = ['mean_system_length_mean', 'mean_queue_length_mean', 
                          'mean_time_in_system_mean', 'mean_waiting_time_mean']
            for key in key_metrics:
                if key in aggregated_metrics:
                    fig.text(0.15, y_pos, f"{key}: {aggregated_metrics[key]:.4f}", fontsize=10)
                    y_pos -= 0.04
            
            pdf.savefig(fig, bbox_inches='tight')
            plt.close()
            
            # Graphiques
            if plots:
                for plot_data in plots:
                    plot_type = plot_data.get('type')
                    fig = None
                    
                    if plot_type == 'queue_length':
                        fig = PlotGenerator.plot_queue_length_over_time(
                            plot_data.get('data', []),
                            plot_data.get('title', 'Évolution de la file'),
                            save_path=None,
                            show=False,
                            return_figure=True
                        )
                    elif plot_type == 'waiting_time_dist':
                        fig = PlotGenerator.plot_waiting_time_distribution(
                            plot_data.get('data', []),
                            plot_data.get('title', 'Distribution des temps d\'attente'),
                            save_path=None,
                            show=False,
                            return_figure=True
                        )
                    elif plot_type == 'theory_vs_sim':
                        fig = PlotGenerator.plot_theory_vs_simulation(
                            plot_data.get('theory', {}),
                            plot_data.get('simulation', {}),
                            plot_data.get('title', 'Comparaison Théorie vs Simulation'),
                            save_path=None,
                            show=False,
                            return_figure=True
                        )
                    
                    if fig:
                        pdf.savefig(fig, bbox_inches='tight')
                        plt.close(fig)
        
        return str(filepath)
    
    def generate_html_report(self,
                            scenario_name: str,
                            theory_metrics: Dict[str, float],
                            simulation_results: Dict[str, Any],
                            aggregated_metrics: Dict[str, float],
                            comparison: Optional[Dict[str, Any]] = None) -> str:
        """
        Génère un rapport HTML
        
        Args:
            scenario_name: Nom du scénario
            theory_metrics: Métriques théoriques
            simulation_results: Résultats de simulation
            aggregated_metrics: Métriques agrégées
            comparison: Comparaison théorie/simulation (optionnel)
        
        Returns:
            Chemin du fichier HTML créé
        """
        filepath = self.reports_dir / f"{scenario_name}_report.html"
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Rapport - {scenario_name}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        h1 {{ color: #333; }}
        h2 {{ color: #666; margin-top: 30px; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #4CAF50; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
    </style>
</head>
<body>
    <h1>Rapport d'analyse - {scenario_name}</h1>
    
    <h2>Métriques théoriques</h2>
    <table>
        <tr><th>Métrique</th><th>Valeur</th></tr>
"""
        
        for key, value in theory_metrics.items():
            html_content += f"        <tr><td>{key}</td><td>{value:.4f}</td></tr>\n"
        
        html_content += """
    </table>
    
    <h2>Métriques simulées (agrégées)</h2>
    <table>
        <tr><th>Métrique</th><th>Moyenne</th><th>Écart-type</th></tr>
"""
        
        for key, value in aggregated_metrics.items():
            if key.endswith('_mean'):
                base_key = key.replace('_mean', '')
                std_key = f"{base_key}_std"
                std_value = aggregated_metrics.get(std_key, 0)
                html_content += f"        <tr><td>{base_key}</td><td>{value:.4f}</td><td>{std_value:.4f}</td></tr>\n"
        
        if comparison:
            html_content += """
    </table>
    
    <h2>Comparaison Théorie vs Simulation</h2>
    <table>
        <tr><th>Métrique</th><th>Ratio</th><th>Erreur relative (%)</th></tr>
"""
            for key, value in comparison.items():
                if key.endswith('_ratio'):
                    base_key = key.replace('_ratio', '')
                    error_key = f"{base_key}_relative_error"
                    error_value = comparison.get(error_key, 0)
                    html_content += f"        <tr><td>{base_key}</td><td>{value:.4f}</td><td>{error_value:.4f}</td></tr>\n"
        
        html_content += """
    </table>
</body>
</html>
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(filepath)

