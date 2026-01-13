"""
Phase 2 Example: UHF and Stability Analysis

This example demonstrates the new Phase 2 features:
1. Unrestricted Hartree-Fock (UHF) calculations
2. Wave function stability analysis
3. Recommended workflow for checking stability
"""

from stabilizer import hf
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def example_rhf_stability():
    """Example 1: Check RHF stability"""
    print("="*70)
    print("Example 1: RHF Stability Analysis")
    print("="*70)
    
    # Load molecule
    # Robust path to data file
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = os.path.join(os.path.dirname(script_dir), 'datasets/BeH2ene/sourcedata/BeH2-1.32.txt')

    solver = hf(data_file)
    
    print(f"Method: {solver.get_spin_type()}")
    print(f"Number of qubits: {solver.num_qubits}")
    print(f"Number of terms: {solver.num_terms}")
    
    # Run calculation
    try:
        solver.run()
        print(f"\nGround state energy: {solver.get_ground_state_energy():.8f} Ha")
    except ValueError as e:
        print(f"\nNote: {e}")
        print("(This is a known limitation for some molecules)")
    
    # Check stability with verbose output
    print("\n" + "-"*70)
    is_stable, inst_type = solver.check_stability(verbose=True)
    
    if not is_stable:
        print(f"\n⚠️  Warning: {inst_type} instability detected!")
        print("Consider using UHF for this system.")
    
    return is_stable, inst_type


def example_uhf_calculation():
    """Example 2: UHF calculation"""
    print("\n\n" + "="*70)
    print("Example 2: Unrestricted Hartree-Fock (UHF)")
    print("="*70)
    
    # Same molecule but with UHF
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = os.path.join(os.path.dirname(script_dir), 'datasets/BeH2ene/sourcedata/BeH2-1.32.txt')
    solver = hf(data_file, unrestricted=True, n_alpha=3, n_beta=3)
    
    print(f"Method: {solver.get_spin_type()}")
    n_alpha, n_beta = solver.get_electron_numbers()
    print(f"Alpha electrons: {n_alpha}")
    print(f"Beta electrons: {n_beta}")
    print(f"Number of qubits: {solver.num_qubits}")
    
    # Run UHF calculation
    try:
        solver.run()
        print(f"\nUHF ground state energy: {solver.get_ground_state_energy():.8f} Ha")
        
        # Check UHF stability
        is_stable, inst_type = solver.check_stability(verbose=True)
        
    except ValueError as e:
        print(f"\nNote: {e}")
        print("(UHF can also encounter entangled states)")


def example_stability_workflow():
    """Example 3: Recommended workflow with stability checking"""
    print("\n\n" + "="*70)
    print("Example 3: Recommended Workflow")
    print("="*70)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = os.path.join(os.path.dirname(script_dir), 'datasets/BeH2ene/sourcedata/BeH2-1.32.txt')
    data_file = '../examples/BeH2ene/sourcedata/BeH2-1.32.txt'
    
    # Step 1: Try RHF first
    print("\nStep 1: Attempting RHF calculation...")
    solver_rhf = hf(data_file)
    
    try:
        solver_rhf.run()
        rhf_energy = solver_rhf.get_ground_state_energy()
        print(f"RHF energy: {rhf_energy:.8f} Ha")
    except ValueError as e:
        print(f"RHF encountered issue: {e}")
        rhf_energy = solver_rhf.get_ground_state_energy()
        print(f"Partial RHF energy: {rhf_energy:.8f} Ha")
    
    # Step 2: Check stability
    print("\nStep 2: Checking RHF stability...")
    is_stable, inst_type = solver_rhf.check_stability()
    
    if is_stable:
        print("✓ RHF solution is stable!")
        print(f"  Final energy: {rhf_energy:.8f} Ha")
    else:
        print(f"✗ RHF solution is unstable: {inst_type}")
        
        # Step 3: If unstable, try UHF
        if inst_type == "RHF->UHF":
            print("\nStep 3: Trying UHF calculation...")
            solver_uhf = hf(data_file, unrestricted=True, n_alpha=3, n_beta=3)
            
            try:
                solver_uhf.run()
                uhf_energy = solver_uhf.get_ground_state_energy()
                print(f"UHF energy: {uhf_energy:.8f} Ha")
                
                # Compare energies
                if uhf_energy < rhf_energy:
                    print(f"\n✓ UHF lowers energy by {rhf_energy - uhf_energy:.8f} Ha")
                    print("  UHF is the better solution for this system.")
                else:
                    print("\n  RHF and UHF give similar energies.")
                    
            except ValueError as e:
                print(f"UHF calculation note: {e}")


def example_energy_analysis_with_stability():
    """Example 4: Combined energy analysis and stability check"""
    print("\n\n" + "="*70)
    print("Example 4: Energy Analysis with Stability Check")
    print("="*70)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = os.path.join(os.path.dirname(script_dir), 'datasets/BeH2ene/sourcedata/BeH2-1.32.txt')
    data_file = '../examples/BeH2ene/sourcedata/BeH2-1.32.txt'
    solver = hf(data_file)
    
    try:
        solver.run()
    except ValueError:
        pass  # Continue even if entangled
    
    # Detailed energy analysis
    print("\nEnergy Analysis:")
    result = solver.analyze_energy(n_dominant=5, verbose=True)
    
    # Stability check
    print("\n")
    is_stable, inst_type = solver.check_stability(verbose=True)
    
    # Combined recommendation
    print("\n" + "-"*70)
    print("RECOMMENDATION")
    print("-"*70)
    if is_stable:
        print("The current RHF solution appears stable.")
        print("No further action needed.")
    else:
        print(f"Instability detected: {inst_type}")
        print("\nSuggested actions:")
        if inst_type == "RHF->UHF":
            print("1. Try unrestricted calculation (UHF)")
            print("   solver = hf(file, unrestricted=True, n_alpha=N, n_beta=N)")
        print("2. Check if molecular geometry is reasonable")
        print("3. Consider using a larger basis set")


if __name__ == '__main__':
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*15 + "PHASE 2 FEATURES DEMONSTRATION" + " "*23 + "║")
    print("║" + " "*15 + "UHF & Stability Analysis" + " "*28 + "║")
    print("╚" + "="*68 + "╝")
    
    try:
        # Run all examples
        example_rhf_stability()
        example_uhf_calculation()
        example_stability_workflow()
        example_energy_analysis_with_stability()
        
        print("\n\n" + "="*70)
        print("All Phase 2 examples completed successfully!")
        print("="*70)
        
    except Exception as e:
        print(f"\nError in examples: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
