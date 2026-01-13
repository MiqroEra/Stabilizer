"""
Stabilizer: HF Stabilizer Finder with Quaternary Tree Algorithm

This package provides tools for finding Hartree-Fock stabilizer states
using a quaternary tree representation of Pauli operators.
"""

from .stabilizer import hf

# Try to import PySCF integration (optional)
try:
    from .pyscf_interface import from_pyscf, load_from_qiskit
    __all__ = ['hf', 'from_pyscf', 'load_from_qiskit']
except ImportError:
    # PySCF/OpenFermion not available
    __all__ = ['hf']

__version__ = "0.2.0"
