"""
Stabilizer - High-performance quantum stabilizer solver

A tool for finding and sorting Hartree-Fock stabilizers using
a high-performance Rust backend with Python interface.

The Pauli operators are stored in a quaternary tree structure,
achieving O(log₄N) complexity when stabilizers are found.
"""

import os
from typing import Union, List, Tuple

try:
    from stabilizer_core import PyHFSolver
    _RUST_AVAILABLE = True
except ImportError:
    _RUST_AVAILABLE = False
    raise ImportError(
        "Rust backend not available. Please build with:\n"
        "  cd stabilizer_core\n"
        "  maturin develop --release\n"
        "\nOr install pre-built wheel:\n"
        "  pip install stabilizer-core"
    )


class hf:
    """
    Hartree-Fock stabilizer solver with high-performance Rust backend.
    
    Supports both Restricted (RHF) and Unrestricted (UHF) Hartree-Fock.
    
    Limitations:
    - Currently cannot handle entangled states
    - Only core and vacuum orbitals can be filled
    
    Example:
        >>> from stabilizer import hf
        >>> 
        >>> # RHF from file
        >>> solver = hf('./data/BeH2-1.32.txt')
        >>> solver.run()
        >>> 
        >>> # UHF calculation
        >>> solver_uhf = hf('./data/O2.txt', unrestricted=True, n_alpha=8, n_beta=8)
        >>> solver_uhf.run()
        >>> 
        >>> # Check stability
        >>> is_stable, instability_type = solver.check_stability()
        >>> print(f"Stable: {is_stable}, Type: {instability_type}")
    """
    
    def __init__(
        self,
        p: Union[str, 'QiskitOperator'],
        unrestricted: bool = False,
        n_alpha: int = None,
        n_beta: int = None
    ):
        """
        Initialize HF solver from file path or Qiskit tensor object.
        
        Args:
            p: Path to operator file, or Qiskit SparsePauliOp object
            unrestricted: If True, use UHF; if False, use RHF (default)
            n_alpha: Number of alpha electrons (for UHF)
            n_beta: Number of beta electrons (for UHF)
        """
        self.operator = []
        self.data = []
        self.unrestricted = unrestricted
        
        if isinstance(p, str):
            if not os.path.exists(p):
                raise FileNotFoundError(f'No such file: {p}')
            self._load_from_file(p)
        else:
            self._load_from_qiskit(p)
        
        # Initialize Rust solver
        spin_type = "UHF" if unrestricted else "RHF"
        self._solver = PyHFSolver(
            self.operator,
            self.data,
            spin_type=spin_type,
            n_alpha=n_alpha,
            n_beta=n_beta
        )
        self.treedepth = len(self.operator[0]) if self.operator else 0
        self.states = ['-?-'] * self.treedepth
        self._sync_from_rust()
    
    def _load_from_file(self, path: str):
        """Load Pauli operators from file."""
        with open(path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    break
                parts = line.split('*')
                if len(parts) != 2:
                    continue
                self.data.append(float(parts[0].strip()))
                self.operator.append(parts[1].strip())
    
    def _load_from_qiskit(self, op):
        """Initialize from Qiskit SparsePauliOp."""
        self.operator = list(op.primitive.paulis.to_labels())
        self.data = op.primitive.coeffs.real.tolist()
    
    def run(self) -> None:
        """
        Run the stabilizer algorithm to find the ground state.
        
        Iteratively identifies and fixes qubits until convergence or
        encountering an entangled state (which cannot be handled).
        
        Raises:
            ValueError: If entangled state encountered
        """
        try:
            self._solver.run()
            self._sync_from_rust()
        except ValueError as e:
            self._sync_from_rust()
            raise
    
    def get_state_energy(self, state_string: str) -> float:
        """
        Calculate the energy of a specific computational basis state.
        
        Args:
            state_string: Binary string representing the state
                         '0' = eigenvalue +1, '1' = eigenvalue -1
                         Example: '000010111101'
        
        Returns:
            Energy of the specified state
        """
        energy = self._solver.get_state_energy(state_string)
        self._sync_from_rust()
        return energy
    
    def _sync_from_rust(self):
        """Synchronize Python state from Rust solver."""
        self.states = self._solver.get_states()
        ops_coeffs = self._solver.get_operators()
        self.operator = [op for op, _ in ops_coeffs]
        self.data = [coeff for _, coeff in ops_coeffs]
    
    def print_remaining_terms(self):
        """Print current state and remaining operator terms."""
        print(f'Remaining {len(self.operator)} terms')
        d = self.treedepth // 2
        print('States:', *self.states[:d], '|', *self.states[d:])
        
        # Sort by absolute value
        indices = sorted(range(len(self.data)), 
                        key=lambda i: abs(self.data[i]), 
                        reverse=True)
        
        for i in indices[:20]:
            op = self.operator[i]
            coeff = self.data[i]
            print(f'{coeff:15.8f}\t{op[:d]}\t{op[d:]}')
    
    def analyze_pauli_contributions(self) -> dict:
        """
        Analyze contributions to total energy by Pauli operator type.
        
        Groups Pauli terms by type (e.g., all ZZ terms, all XX terms, etc.)
        and sums their contributions to the total energy.
        
        Returns:
            Dictionary mapping operator type to energy contribution
            Example: {'I': 1.0, 'Z2': -0.5, 'X2': -0.1, 'mixed': 0.05}
        """
        contributions = self._solver.analyze_pauli_contributions()
        return dict(contributions)
    
    def analyze_energy_by_order(self) -> dict:
        """
        Analyze energy breakdown by number of non-identity operators.
        
        Returns:
            Dictionary with keys:
                'orders': List of (order, energy, count) tuples
                'total': Total energy
                
            Where:
                - order: Number of non-identity operators (0, 1, 2, ...)
                - energy: Total contribution from terms of this order
                - count: Number of terms of this order
        """
        order_data = self._solver.analyze_energy_by_order()
        total_energy = sum(energy for _, energy, _ in order_data)
        
        return {
            'orders': order_data,
            'total': total_energy
        }
    
    def get_dominant_terms(self, n: int = 10) -> List[Tuple[str, float]]:
        """
        Get the n largest contributing Pauli terms.
        
        Args:
            n: Number of dominant terms to return (default: 10)
            
        Returns:
            List of (pauli_string, coefficient) tuples, sorted by
            absolute value of coefficient in descending order
        """
        return self._solver.get_dominant_terms(n)
    
    def analyze_energy(self, verbose: bool = False) -> dict:
        """
        Comprehensive energy analysis combining all analysis methods.
        
        Args:
            verbose: If True, print formatted analysis to stdout
            
        Returns:
            Dictionary with complete energy analysis:
                - 'total_energy': Total ground state energy
                - 'num_terms': Number of Pauli terms
                - 'num_qubits': Number of qubits
                - 'pauli_types': Contributions by Pauli type
                - 'by_order': Contributions by operator order
                - 'dominant_terms': Top 10 contributing terms
        """
        result = {
            'total_energy': self.get_ground_state_energy(),
            'num_terms': len(self.operator),
            'num_qubits': self.treedepth,
            'pauli_types': self.analyze_pauli_contributions(),
            'by_order': self.analyze_energy_by_order(),
            'dominant_terms': self.get_dominant_terms(10)
        }
        
        if verbose:
            print("\n" + "="*60)
            print("ENERGY ANALYSIS")
            print("="*60)
            print(f"Total Energy: {result['total_energy']:.10f} Ha")
            print(f"Number of Qubits: {result['num_qubits']}")
            print(f"Number of Pauli Terms: {result['num_terms']}")
            
            print("\nContributions by Pauli Type:")
            for pauli_type, energy in sorted(result['pauli_types'].items(), 
                                            key=lambda x: abs(x[1]), 
                                            reverse=True):
                print(f"  {pauli_type:10s}: {energy:12.6f} Ha")
            
            print("\nContributions by Operator Order:")
            for order, energy, count in result['by_order']['orders']:
                print(f"  Order {order}: {energy:12.6f} Ha ({count} terms)")
            
            print("\nDominant Terms:")
            for i, (pauli_str, coeff) in enumerate(result['dominant_terms'], 1):
                print(f"  {i:2d}. {pauli_str:20s}: {coeff:12.6f}")
            
            print("="*60)
        
        return result
    
    def get_ground_state_energy(self) -> float:
        """
        Get the ground state energy after running the calculation.
        
        Returns:
            Ground state energy in atomic units (Hartree)
        """
        return self._solver.get_system_energy()
    
    def check_stability(self, verbose: bool = False) -> Tuple[bool, str]:
        """
        Check the stability of the current wave function.
        
        For RHF solutions, checks for RHF->UHF instability.
        For UHF solutions, checks for internal/external instabilities.
        
        Args:
            verbose: If True, print detailed stability information
        
        Returns:
            Tuple of (is_stable, instability_type):
                - is_stable: True if wave function is stable
                - instability_type: "stable", "RHF->UHF", "internal", or "external"
        
        Example:
            >>> solver = hf('./data/BeH2-1.32.txt')
            >>> solver.run()
            >>> is_stable, inst_type = solver.check_stability(verbose=True)
            >>> if not is_stable:
            >>>     print(f"Warning: {inst_type} instability detected!")
        """
        is_stable, instability_type = self._solver.check_stability()
        
        if verbose:
            print("\n" + "="*60)
            print("STABILITY ANALYSIS")
            print("="*60)
            print(f"Method: {self._solver.get_spin_type()}")
            print(f"Stable: {'Yes' if is_stable else 'No'}")
            if not is_stable:
                print(f"Instability Type: {instability_type}")
                if instability_type == "RHF->UHF":
                    print("\nRecommendation: Try unrestricted calculation (UHF)")
                    print("  solver = hf(file, unrestricted=True)")
                elif instability_type == "internal":
                    print("\nRecommendation: Solution may not be at true minimum")
                elif instability_type == "external":
                    print("\nRecommendation: Check for charge transfer states")
            print("="*60)
        
        return is_stable, instability_type
    
    def get_spin_type(self) -> str:
        """
        Get the spin restriction type (RHF or UHF).
        
        Returns:
            "RHF" for restricted or "UHF" for unrestricted
        """
        return self._solver.get_spin_type()
    
    def get_electron_numbers(self) -> Tuple[int, int]:
        """
        Get the number of alpha and beta electrons (for UHF).
        
        Returns:
            Tuple of (n_alpha, n_beta) or (None, None) for RHF
        """
        return self._solver.get_electron_numbers()
    
    def get_states(self) -> List[str]:
        """
        Get the current stabilizer states.
        
        Returns:
            List of state strings, one per qubit
            Format: 'Z(1)', 'Z(-1)', '-?-' (unknown)
        """
        return self.states.copy()
    
    @property
    def num_qubits(self) -> int:
        """Number of qubits in the system."""
        return self.treedepth
    
    @property
    def num_terms(self) -> int:
        """Number of Pauli terms in the Hamiltonian."""
        return self._solver.num_terms()


__version__ = "0.2.0"
__all__ = ['hf']
