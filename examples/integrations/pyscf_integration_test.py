"""
Test PySCF integration with H2 molecule.

This example demonstrates the full PySCF integration workflow:
1. Define molecule geometry
2. Convert to Pauli Hamiltonian using from_pyscf()
3. Run HF stabilizer calculation
4. Compare with expected HF energy
"""

import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

try:
    from stabilizer import from_pyscf
    print("[OK] PySCF integration available")
except ImportError as e:
    print(f"[ERROR] PySCF integration not available: {e}")
    print("\nInstall required packages:")
    print("  pip install pyscf openfermion")
    sys.exit(1)


def main():
    print("="*70)
    print("PYSCF INTEGRATION TEST - H2 MOLECULE")
    print("="*70)
    
    # Define H2 molecule at equilibrium bond length
    h2_geometry = """
    H 0.0 0.0 0.0
    H 0.0 0.0 0.74
    """
    
    print("\nMolecule: H2")
    print("Bond length: 0.74 Angstrom")
    print("Basis set: sto-3g")
    print("")
    
    try:
        # Convert PySCF molecule to stabilizer solver
        print("Step 1: Converting PySCF molecule to Pauli Hamiltonian...")
        solver = from_pyscf(
            h2_geometry,
            basis='sto-3g',
            transform='jordan_wigner'
        )
        
        print(f"\nSystem information:")
        print(f"  Qubits: {solver.num_qubits}")
        print(f"  Pauli terms: {solver.num_terms}")
        
        # Run stabilizer calculation
        print("\nStep 2: Running HF stabilizer calculation...")
        solver.run()
        
        # Get results
        energy = solver.get_ground_state_energy()
        states = solver.get_states()
        
        print("\n" + "="*70)
        print("RESULTS")
        print("="*70)
        print(f"Ground state energy: {energy:.10f} Ha")
        print(f"Stabilizer states: {states}")
        
        # Expected HF/STO-3G energy for H2 at 0.74 Å
        expected_energy = -1.117  # Approximate
        error = abs(energy - expected_energy)
        
        print(f"\nExpected HF/STO-3G energy: ~{expected_energy:.3f} Ha")
        print(f"Difference: {error:.6f} Ha")
        
        if error < 0.01:
            print("\n[OK] Result matches expected HF energy!")
        else:
            print(f"\n[WARNING] Large difference ({error:.6f} Ha) - please verify")
        
        # Energy analysis
        print("\n" + "="*70)
        print("ENERGY ANALYSIS")
        print("="*70)
        
        analysis = solver.analyze_energy(verbose=False)
        
        print(f"\nPauli contributions:")
        for pauli_type, contrib in analysis['pauli_types'].items():
            print(f"  {pauli_type:10s}: {contrib:12.6f} Ha")
        
        print(f"\nDominant terms (top 5):")
        for pauli_str, coeff in analysis['dominant_terms'][:5]:
            print(f"  {pauli_str:10s}: {coeff:12.8f}")
        
        print("\n" + "="*70)
        print("TEST COMPLETED SUCCESSFULLY")
        print("="*70)
        
        return 0
        
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
