"""
Script principal pour exécuter tous les scénarios
"""

import sys
from pathlib import Path

# Ajouter le répertoire scenarios au path
sys.path.insert(0, str(Path(__file__).parent))

from scenarios import scenario1_basic, scenario2_complex, scenario3_network, scenario4_practical


def main():
    """
    Exécute tous les scénarios
    """
    print("=" * 80)
    print("EXÉCUTION DE TOUS LES SCÉNARIOS")
    print("=" * 80)
    
    scenarios = [
        ("Scénario 1 : M/M/1", scenario1_basic.run_scenario1),
        ("Scénario 2 : M/M/c", scenario2_complex.run_scenario2),
        ("Scénario 3 : M/G/1", scenario3_network.run_scenario3),
        ("Scénario 4 : Application pratique", scenario4_practical.run_scenario4),
    ]
    
    for name, func in scenarios:
        try:
            print(f"\n\n{'=' * 80}")
            print(f"EXÉCUTION : {name}")
            print(f"{'=' * 80}\n")
            func()
        except Exception as e:
            print(f"\n❌ ERREUR lors de l'exécution de {name}:")
            print(f"   {e}")
            import traceback
            traceback.print_exc()
            continue
    
    print("\n\n" + "=" * 80)
    print("TOUS LES SCÉNARIOS ONT ÉTÉ EXÉCUTÉS")
    print("=" * 80)


if __name__ == "__main__":
    main()

