# Stabilizer HF Solver Tutorial

A step-by-step guide to using the Stabilizer HF solver for quantum chemistry calculations.

## Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Basic Usage](#basic-usage)
4. [Energy Analysis](#energy-analysis)
5. [Command-Line Interface](#command-line-interface)
6. [Understanding Results](#understanding-results)
7. [Advanced Topics](#advanced-topics)
8. [Phase 2 Features: UHF and Stability Analysis](#phase-2-features-uhf-and-stability-analysis)
9. [Troubleshooting](#troubleshooting)

## Introduction

The Stabilizer HF (Hartree-Fock) solver uses a quaternary tree algorithm to find ground state energies of quantum systems represented as Pauli Hamiltonians. It's particularly efficient for single-reference systems. For more on the underlying math, see [Theoretical Background](THEORY.md).

### When to Use This Tool

✅ **Good for:**
- Single-reference quantum systems
- Systems with weak electron correlation
- Quick ground state energy estimates
- Educational purposes

❌ **Not suitable for:**
- Multi-reference systems (strongly correlated)
- Systems with significant entanglement
- High-accuracy post-HF calculations (use CCSD, CASSCF instead)

## Installation

### Prerequisites
- Python 3.8 or higher
- Rust toolchain (for building from source)

See the [Detailed Installation Guide](INSTALLATION.md) for OS-specific instructions.

### Quick Install
```bash
cd stabilizer_core
maturin develop --release
```

### Verify Installation
```python
from stabilizer import hf
print("Installation successful!")
```

## Basic Usage

### Step 1: Prepare Your Hamiltonian

Create a text file with Pauli operators:

**File: `my_system.txt`**
```
-1.0*ZI
-0.5*IZ
0.1*II
```

Format: `coefficient*PauliString`

### Step 2: Run the Calculation

```python
from stabilizer import hf

# Initialize solver
solver = hf('my_system.txt')

# Run calculation
solver.run()

# Get results
energy = solver.get_ground_state_energy()
states = solver.get_states()

print(f"Ground state energy: {energy:.10f} Ha")
print(f"Stabilizer states: {states}")
```

**Output:**
```
System energy: 0.10000000
Leading term: ZI -1.00000000
Setting qubit 0 to Z(1)
System energy: -0.90000000
Leading term: IZ -0.50000000
Setting qubit 1 to Z(1)
System energy: -1.40000000
Converged! Only identity term remains.

Ground state energy: -1.4000000000 Ha
Stabilizer states: ['Z(1)', 'Z(1)']
```

### Step 3: Query Specific States

```python
# Calculate energy of a specific state
# State string: '0' = Z(-1), '1' = Z(1)
energy_00 = solver.get_state_energy('00')
energy_01 = solver.get_state_energy('01')
energy_11 = solver.get_state_energy('11')

print(f"Energy |00⟩: {energy_00:.6f} Ha")
print(f"Energy |01⟩: {energy_01:.6f} Ha")
print(f"Energy |11⟩: {energy_11:.6f} Ha")
```

## Energy Analysis

### Analyze by Pauli Operator Type

See which types of operators contribute most to the energy:

```python
analysis = solver.analyze_pauli_contributions()

for pauli_type, energy in analysis.items():
    print(f"{pauli_type:10s}: {energy:12.6f} Ha")
```

**Example Output:**
```
I         :    -1.400000 Ha
```

Pauli types: `I`, `Z`, `X`, `Y`, `Z2` (two Z's), `X2`, `mixed`, etc.

### Analyze by Operator Order

Group contributions by number of non-identity operators:

```python
order_analysis = solver.analyze_energy_by_order()

for order, (energy, count) in order_analysis.items():
    avg_contribution = energy / count if count > 0 else 0
    print(f"Order {order}: {energy:10.6f} Ha ({count:3d} terms, avg: {avg_contribution:.6f})")
```

**Example Output:**
```
Order 0:  -1.400000 Ha (  1 terms, avg: -1.400000)
```

### Extract Dominant Terms

Find the most important Pauli terms:

```python
dominant = solver.get_dominant_terms(n=10)

print("\nTop 10 contributing terms:")
print(f"{'Pauli String':<20s} {'Coefficient':>15s}")
print("-" * 40)
for pauli_str, coeff in dominant:
    print(f"{pauli_str:<20s} {coeff:15.8f}")
```

### Comprehensive Analysis

Get everything in one call:

```python
analysis = solver.analyze_energy(verbose=True)
# Prints formatted analysis to console

# Access the dictionary
print(f"\nTotal energy: {analysis['total_energy']:.10f} Ha")
print(f"Number of qubits: {analysis['num_qubits']}")
print(f"Number of terms: {analysis['num_terms']}")
```

## Command-Line Interface

### Basic Run

```bash
python -m stabilizer.cli run my_system.txt
```

### With Timing

```bash
python -m stabilizer.cli run my_system.txt --timing
```

### Save Results to JSON

```bash
python -m stabilizer.cli run my_system.txt --output results.json
```

**results.json:**
```json
{
  "input_file": "my_system.txt",
  "energy": -1.4,
  "states": ["Z(1)", "Z(1)"],
  "num_qubits": 2,
  "num_terms": 1
}
```

### Analyze System

```bash
python -m stabilizer.cli analyze my_system.txt --verbose
```

### Quiet Mode

```bash
python -m stabilizer.cli run my_system.txt --quiet
```

## Understanding Results

### Stabilizer States

The solver finds a product state that minimizes energy. States are represented as:
- `Z(1)`: Eigenstate of Z with eigenvalue +1 (computational basis |1⟩)
- `Z(-1)`: Eigenstate of Z with eigenvalue -1 (computational basis |0⟩)

### Energy Convergence

The algorithm iteratively:
1. Identifies the leading energy term
2. Collapses qubits to minimize that term
3. Updates the Hamiltonian
4. Repeats until converged

**Example progression:**
```
System energy: 0.10000000      # Initial
Leading term: ZI -1.00000000
Setting qubit 0 to Z(1)
System energy: -0.90000000     # After fixing qubit 0
Leading term: IZ -0.50000000
Setting qubit 1 to Z(1)
System energy: -1.40000000     # After fixing qubit 1
Converged!                      # No more terms to collapse
```

### Interpreting Pauli Strings

- `II`: Identity on both qubits (constant energy shift)
- `ZI`: Z on qubit 0, identity on qubit 1
- `IZ`: Identity on qubit 0, Z on qubit 1
- `ZZ`: Z on both qubits (two-body interaction)
- `XX`, `YY`: Entangling terms (may cause convergence issues)

## Advanced Topics

### Working with Qiskit

```python
from qiskit.quantum_info import SparsePauliOp
from stabilizer import hf

# Create Pauli operator in Qiskit
pauli_list = [
    ("II", 0.1),
    ("ZI", -1.0),
    ("IZ", -0.5)
]
qiskit_op = SparsePauliOp.from_list(pauli_list)

# Use with stabilizer solver
solver = hf(qiskit_op)
solver.run()
```

### Properties

```python
# System information
print(f"Number of qubits: {solver.num_qubits}")
print(f"Number of Pauli terms: {solver.num_terms}")

# After running, num_terms decreases as terms collapse
solver.run()
print(f"Remaining terms: {solver.num_terms}")  # Usually 1 (identity)
```

### Error Handling

```python
try:
    solver = hf('my_system.txt')
    solver.run()
except FileNotFoundError:
    print("Hamiltonian file not found!")
except ValueError as e:
    if "entangled" in str(e).lower():
        print("System has entangled states - HF method cannot handle this.")
        print("Consider using CASSCF or DMRG methods instead.")
    else:
        raise
```

## Troubleshooting

For a more comprehensive list of issues, please refer to the [FAQ](FAQ.md).

### Error: "Cannot deal with entangled state!"

**Cause:** Your system has multi-reference character (strong correlation).

**Solutions:**
1. Use a different method (CASSCF, DMRG, FCI)
2. Modify your Hamiltonian to remove entangling terms
3. Use the solver up to the point of failure for partial analysis

**Example:**
```python
try:
    solver.run()
except ValueError as e:
    print(f"Partial result before entanglement: {solver.get_ground_state_energy():.6f} Ha")
```

### Very Slow Convergence

**Cause:** Large system or many terms.

**Solutions:**
1. Use release build: `maturin develop --release`
2. Simplify the Hamiltonian (fewer terms)
3. Check for redundant terms

### Unexpected Energy Values

**Checks:**
1. Verify Hamiltonian file format (coefficient*PauliString)
2. Check for typos in Pauli strings
3. Compare with expected reference energy
4. Use `analyze_energy()` to see term-by-term breakdown

### File Not Found

```python
import os
from stabilizer import hf

file_path = 'my_system.txt'
if not os.path.exists(file_path):
    print(f"File not found: {file_path}")
    print(f"Current directory: {os.getcwd()}")
else:
    solver = hf(file_path)
```

## Phase 2 Features: UHF and Stability Analysis

### Unrestricted Hartree-Fock (UHF)

UHF allows alpha and beta electrons to have different spatial orbitals, which is important for:
- Open-shell systems (radicals, transition metals)
- Systems with significant spin polarization
- Cases where RHF shows instabilities

#### Using UHF

```python
from stabilizer import hf

# RHF calculation (default)
solver_rhf = hf('./data/molecule.txt')
solver_rhf.run()

# UHF calculation
solver_uhf = hf('./data/molecule.txt', 
                unrestricted=True,
                n_alpha=5,  # Number of alpha electrons
                n_beta=5)   # Number of beta electrons
solver_uhf.run()

# Check which method was used
print(f"Method: {solver_uhf.get_spin_type()}")  # Prints "UHF"

# Get electron numbers
n_alpha, n_beta = solver_uhf.get_electron_numbers()
print(f"α electrons: {n_alpha}, β electrons: {n_beta}")
```

### Stability Analysis

Check if your wave function is at a true minimum or if lowering the energy is possible by breaking symmetry.

#### Basic Stability Check

```python
from stabilizer import hf

# Run calculation
solver = hf('./data/molecule.txt')
solver.run()

# Check stability
is_stable, instability_type = solver.check_stability()

if is_stable:
    print("✓ Solution is stable!")
else:
    print(f"✗ Instability detected: {instability_type}")
```

#### Stability Types

- **`"stable"`**: Wave function is at a minimum
- **`"RHF->UHF"`**: RHF can lower energy by going to UHF
- **`"internal"`**: UHF internal instability (spin-conserving)
- **`"external"`**: UHF external instability (charge transfer)

#### Verbose Stability Analysis

```python
# Get detailed stability information
is_stable, inst_type = solver.check_stability(verbose=True)
```

Example output:
```
============================================================
STABILITY ANALYSIS
============================================================
Method: RHF
Stable: No
Instability Type: RHF->UHF

Recommendation: Try unrestricted calculation (UHF)
  solver = hf(file, unrestricted=True)
============================================================
```

### Recommended Workflow

```python
from stabilizer import hf

# Step 1: Try RHF first (faster, more stable)
print("Step 1: RHF calculation")
solver = hf('./data/molecule.txt')
solver.run()
rhf_energy = solver.get_ground_state_energy()
print(f"RHF Energy: {rhf_energy:.6f} Ha")

# Step 2: Check stability
print("\nStep 2: Checking stability")
is_stable, inst_type = solver.check_stability()

if not is_stable and inst_type == "RHF->UHF":
    # Step 3: Try UHF if unstable
    print("\nStep 3: Trying UHF")
    solver_uhf = hf('./data/molecule.txt', 
                    unrestricted=True,
                    n_alpha=6, n_beta=6)
    solver_uhf.run()
    uhf_energy = solver_uhf.get_ground_state_energy()
    print(f"UHF Energy: {uhf_energy:.6f} Ha")
    
    if uhf_energy < rhf_energy:
        print(f"✓ UHF lowers energy by {rhf_energy - uhf_energy:.6f} Ha")
    else:
        print("RHF solution is acceptable")
else:
    print(f"RHF solution is stable ({inst_type})")
```

### When to Use UHF

**Use UHF when:**
1. RHF shows instability: `check_stability()` returns `"RHF->UHF"`
2. Open-shell systems (odd number of electrons)
3. Systems with unpaired spins (O₂, radicals, etc.)
4. Transition metal complexes
5. Bond-breaking scenarios

**Stick with RHF when:**
1. Closed-shell systems show stability
2. Need faster calculations
3. Want to maintain spin symmetry
4. System has weak correlation

### Combining Features

```python
from stabilizer import hf

# Run UHF with full energy analysis and stability check
solver = hf('./data/O2.txt', unrestricted=True, n_alpha=8, n_beta=8)
solver.run()

# Energy analysis
print("\n=== Energy Analysis ===")
result = solver.analyze_energy(n_dominant=10, verbose=True)

# Stability check  
print("\n=== Stability Check ===")
is_stable, inst_type = solver.check_stability(verbose=True)

# Final recommendation
if is_stable:
    print(f"\n✓ UHF solution is stable at {solver.get_ground_state_energy():.6f} Ha")
else:
    print(f"\n⚠️ Further optimization may be needed ({inst_type})")
```

### Example: Open-Shell System

```python
# Oxygen molecule (O₂) - classic case for UHF
from stabilizer import hf

# O₂ has 16 electrons, often shows RHF instability
solver = hf('./data/O2.txt', unrestricted=True, n_alpha=8, n_beta=8)
solver.run()

print(f"Method: {solver.get_spin_type()}")
print(f"Energy: {solver.get_ground_state_energy():.6f} Ha")

# Check if this UHF solution is stable
is_stable, _ = solver.check_stability()
print(f"Stable: {is_stable}")
```

## Next Steps

1. **Explore Examples**: Check `examples/phase2_demo.py` for complete Phase 2 examples
2. **Read API Documentation**: See `docs/API.md` for all methods
3. **Try Different Systems**: Test stability on various molecules
4. **Integrate with Workflow**: Use with PySCF, Qiskit, or other tools

## Further Reading

- [API Reference](API.md)
- [GitHub Examples](https://github.com/MiqroEra/Stabilizer/tree/main/examples)
- Original repository: https://github.com/MiqroEra/Stabilizer
