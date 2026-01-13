"""
PySCF Integration for Stabilizer

This module provides utilities to convert PySCF molecule objects
into Pauli Hamiltonian format compatible with the Stabilizer solver.

Requires: pyscf, openfermion
Install with: pip install pyscf openfermion
"""

import os
import tempfile
from typing import Union, Tuple
import numpy as np

try:
    from pyscf import gto, scf, ao2mo
    PYSCF_AVAILABLE = True
except ImportError:
    PYSCF_AVAILABLE = False

try:
    import openfermion as of
    from openfermion.transforms import jordan_wigner, bravyi_kitaev
    from openfermion.ops import FermionOperator
    OPENFERMION_AVAILABLE = True
except ImportError:
    OPENFERMION_AVAILABLE = False


def _check_dependencies():
    """Check if all required packages are installed."""
    missing = []
    if not PYSCF_AVAILABLE:
        missing.append("pyscf")
    if not OPENFERMION_AVAILABLE:
        missing.append("openfermion")
    
    if missing:
        raise ImportError(
            f"Missing required packages: {', '.join(missing)}\n"
            f"Install with: pip install {' '.join(missing)}"
        )


def _pyscf_to_molecular_hamiltonian(mol, mf):
    """
    Convert PySCF mean-field object to OpenFermion molecular Hamiltonian.
    
    Parameters
    ----------
    mol : pyscf.gto.Mole
        PySCF molecule object
    mf : pyscf.scf.RHF
        Converged mean-field object
        
    Returns
    -------
    openfermion.ops.FermionOperator
        Molecular Hamiltonian in fermion basis
    """
    # Get one-electron and two-electron integrals
    h1e = mf.get_hcore()  # One-electron integrals
    eri = ao2mo.restore(1, mf._eri, mol.nao_nr())  # Two-electron integrals
    
    # Nuclear repulsion energy
    nuc_energy = mol.energy_nuc()
    
    # Number of spatial orbitals
    n_orbitals = mol.nao_nr()
    
    # Build molecular Hamiltonian in OpenFermion format
    hamiltonian = FermionOperator.zero()
    
    # Add nuclear repulsion (constant term)
    hamiltonian += FermionOperator('', nuc_energy)
    
    # Add one-electron terms: sum_pq h_pq a†_p a_q
    for p in range(n_orbitals):
        for q in range(n_orbitals):
            coeff = h1e[p, q]
            if abs(coeff) > 1e-12:
                # Spin up
                hamiltonian += FermionOperator(f'{2*p}^ {2*q}', coeff)
                # Spin down
                hamiltonian += FermionOperator(f'{2*p+1}^ {2*q+1}', coeff)
    
    # Add two-electron terms: (1/2) sum_pqrs (pq|rs) a†_p a†_q a_s a_r
    for p in range(n_orbitals):
        for q in range(n_orbitals):
            for r in range(n_orbitals):
                for s in range(n_orbitals):
                    coeff = 0.5 * eri[p, q, r, s]
                    if abs(coeff) > 1e-12:
                        # Same spin (up-up)
                        hamiltonian += FermionOperator(
                            f'{2*p}^ {2*q}^ {2*s} {2*r}', coeff
                        )
                        # Same spin (down-down)
                        hamiltonian += FermionOperator(
                            f'{2*p+1}^ {2*q+1}^ {2*s+1} {2*r+1}', coeff
                        )
                        # Different spin (up-down)
                        hamiltonian += FermionOperator(
                            f'{2*p}^ {2*q+1}^ {2*s+1} {2*r}', coeff
                        )
                        # Different spin (down-up)
                        hamiltonian += FermionOperator(
                            f'{2*p+1}^ {2*q}^ {2*s} {2*r+1}', coeff
                        )
    
    return hamiltonian


def _openfermion_to_pauli_format(qubit_op: 'of.QubitOperator') -> Tuple[list, list]:
    """
    Convert OpenFermion QubitOperator to our Pauli string format.
    
    Parameters
    ----------
    qubit_op : openfermion.QubitOperator
        OpenFermion qubit operator
        
    Returns
    -------
    pauli_strings : list of str
        Pauli strings (e.g., 'XYZII')
    coefficients : list of float
        Coefficients for each Pauli string
    """
    pauli_strings = []
    coefficients = []
    
    # Get number of qubits
    n_qubits = of.count_qubits(qubit_op)
    
    for term, coeff in qubit_op.terms.items():
        # term is a tuple like ((0, 'X'), (1, 'Y'), (3, 'Z'))
        # Build Pauli string
        pauli_list = ['I'] * n_qubits
        
        for qubit_idx, pauli_op in term:
            pauli_list[qubit_idx] = pauli_op
        
        pauli_str = ''.join(pauli_list)
        
        # Handle complex coefficients
        if isinstance(coeff, complex):
            if abs(coeff.imag) < 1e-12:
                coeff = coeff.real
            else:
                raise ValueError(
                    f"Complex coefficient detected: {coeff}\n"
                    "Hamiltonian should be Hermitian with real eigenvalues."
                )
        
        pauli_strings.append(pauli_str)
        coefficients.append(float(coeff))
    
    return pauli_strings, coefficients


def pauli_hamiltonian_from_pyscf(
    mol_input: Union[str, 'gto.Mole'],
    basis: str = 'sto-3g',
    method: str = 'RHF',
    charge: int = 0,
    spin: int = 0,
    transform: str = 'jordan_wigner',
    remove_identity: bool = False
) -> str:
    """
    Convert PySCF molecule to Pauli Hamiltonian representation.
    
    Examples
    --------
    >>> from stabilizer.pyscf_interface import pauli_hamiltonian_from_pyscf
    >>> mol_string = "H 0.0 0.0 0.0; H 0.0 0.0 0.74"
    >>> ham_file = pauli_hamiltonian_from_pyscf(mol_string, basis='sto-3g')
    """
    _check_dependencies()
    
    if method.upper() != 'RHF':
        raise ValueError(f"Method '{method}' not yet supported. Use 'RHF'.")
    
    if transform not in ['jordan_wigner', 'bravyi_kitaev']:
        raise ValueError(f"Transform '{transform}' not supported.")
    
    # Build molecule
    if isinstance(mol_input, str):
        if os.path.exists(mol_input):
            with open(mol_input, 'r') as f:
                geom = f.read()
        else:
            geom = mol_input
        
        mol = gto.Mole()
        mol.atom = geom
        mol.basis = basis
        mol.charge = charge
        mol.spin = spin
        mol.build()
    else:
        mol = mol_input
    
    # Run RHF calculation
    print(f"Running {method} calculation with basis {basis}...")
    mf = scf.RHF(mol)
    mf.verbose = 0
    energy = mf.kernel()
    
    if not mf.converged:
        raise RuntimeError("SCF calculation did not converge")
    
    print(f"HF energy: {energy:.8f} Ha")
    
    # Convert to fermion Hamiltonian
    print("Converting to fermion Hamiltonian...")
    fermion_hamiltonian = _pyscf_to_molecular_hamiltonian(mol, mf)
    
    # Transform to qubits
    print(f"Applying {transform} transform...")
    if transform == 'jordan_wigner':
        qubit_hamiltonian = jordan_wigner(fermion_hamiltonian)
    else:
        qubit_hamiltonian = bravyi_kitaev(fermion_hamiltonian)
    
    # Optionally remove identity
    constant_term = None
    if remove_identity:
        if () in qubit_hamiltonian.terms:
            constant_term = qubit_hamiltonian.terms[()]
            print(f"Removing identity term: {constant_term:.6f} Ha")
            qubit_hamiltonian.terms.pop(())
    
    # Convert to our format
    print(f"Converting to Pauli format...")
    pauli_strings, coefficients = _openfermion_to_pauli_format(qubit_hamiltonian)
    
    # Write to temporary file
    temp_file = tempfile.NamedTemporaryFile(
        mode='w', suffix='.txt', delete=False, prefix='pyscf_hamiltonian_'
    )
    
    for pauli_str, coeff in zip(pauli_strings, coefficients):
        if abs(coeff) > 1e-12:
            temp_file.write(f"{coeff:.16f}*{pauli_str}\n")
    
    temp_file.close()
    
    n_qubits = of.count_qubits(qubit_hamiltonian)
    if constant_term is not None:
        n_qubits = max(n_qubits, 1)
        
    print(f"Pauli Hamiltonian saved to: {temp_file.name}")
    print(f"Number of qubits: {n_qubits}")
    print(f"Number of Pauli terms: {len(pauli_strings)}")
    if constant_term is not None:
        print(f"(Identity term {constant_term:.6f} Ha was removed)")
    
    return temp_file.name


def from_pyscf(mol_input, basis='sto-3g', method='RHF', **kwargs):
    """
    Create a Stabilizer HF solver directly from a PySCF molecule.
    
    Examples
    --------
    >>> from stabilizer import from_pyscf
    >>> mol = "H 0.0 0.0 0.0; H 0.0 0.0 0.74"
    >>> solver = from_pyscf(mol, basis='sto-3g')
    >>> solver.run()
    """
    from .stabilizer import hf
    
    ham_file = pauli_hamiltonian_from_pyscf(
        mol_input, basis=basis, method=method, **kwargs
    )
    
    solver = hf(ham_file)
    return solver


def save_pauli_hamiltonian(pauli_strings, coefficients, output_file):
    """Save Pauli operator terms to file."""
    with open(output_file, 'w') as f:
        for pauli_str, coeff in zip(pauli_strings, coefficients):
            f.write(f"{coeff:.16f}*{pauli_str}\n")


def load_from_qiskit(qubit_op, output_file=None):
    """Convert Qiskit SparsePauliOp to Stabilizer format."""
    try:
        from qiskit.quantum_info import SparsePauliOp
    except ImportError:
        raise ImportError("Qiskit not installed: pip install qiskit")
    
    if output_file is None:
        fd, output_file = tempfile.mkstemp(suffix='.txt', prefix='qiskit_ham_')
        os.close(fd)
    
    pauli_strings = []
    coefficients = []
    
    for pauli, coeff in zip(qubit_op.paulis, qubit_op.coeffs):
        pauli_str = str(pauli)[::-1]  # Qiskit uses reverse ordering
        
        if isinstance(coeff, complex):
            if abs(coeff.imag) > 1e-12:
                raise ValueError("Complex coefficient detected")
            coeff = coeff.real
        
        pauli_strings.append(pauli_str)
        coefficients.append(float(coeff))
    
    save_pauli_hamiltonian(pauli_strings, coefficients, output_file)
    return output_file
