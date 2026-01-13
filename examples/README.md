# Examples

This directory contains organized usage examples for the Stabilizer HF solver.

## Directory Structure

```
examples/
├── basic/              # Basic usage examples
├── advanced/           # Advanced features
├── benchmarks/         # Performance tests
├── datasets/           # Hamiltonian data files
└── integrations/       # External tool integrations
```

## Basic Examples (`basic/`)

### 1. API Demo
**File**: [basic/api_demo.py](basic/api_demo.py)

Demonstrates basic Python API usage:
```bash
python examples/basic/api_demo.py
```

Shows:
- Loading Hamiltonians from files
- Running calculations
- Getting results
- Querying specific states

### 2. CLI Demo
**File**: [basic/cli_demo.py](basic/cli_demo.py)

Command-line interface examples:
```bash
python examples/basic/cli_demo.py
```

Demonstrates:
- Basic CLI usage
- JSON output format
- Timing mode
- Analyze command

### 3. Real H₂ Molecule
**File**: [basic/h2_real_molecule.py](basic/h2_real_molecule.py)

Real hydrogen molecule calculation at equilibrium geometry:
```bash
python examples/basic/h2_real_molecule.py
```

Features:
- 4 qubits, 15 Pauli terms
- STO-3G basis set, R=0.74Å
- Converges to single-reference ground state
- Shows typical quantum chemistry workflow

## Advanced Examples (`advanced/`)

### 4. Energy Analysis Demo
**File**: [advanced/energy_analysis_demo.py](advanced/energy_analysis_demo.py)

Comprehensive energy decomposition analysis:
```bash
python examples/advanced/energy_analysis_demo.py
```

Demonstrates:
- Pauli operator type grouping
- Operator order analysis
- Dominant term extraction
- Comprehensive analysis with formatted output

### 5. Phase 2 Demo (UHF & Stability)
**File**: [advanced/phase2_demo.py](advanced/phase2_demo.py)

UHF and stability analysis features:
```bash
python examples/advanced/phase2_demo.py
```

Shows:
- RHF stability checking
- UHF calculations for open-shell systems
- Recommended workflows
- Combined energy analysis with stability checks

## Benchmark Examples (`benchmarks/`)

### 6. Performance Scaling
**File**: [benchmarks/performance_scaling.py](benchmarks/performance_scaling.py)

Tests performance across different system sizes:
```bash
python examples/benchmarks/performance_scaling.py
```

Tests:
- 10, 20, 50, 100, 200 qubit systems
- Timing measurements
- Scalability analysis
- Phase 4 Rayon parallelization benefits

### 7. Real Chemistry Benchmark
**File**: [benchmarks/real_chem_benchmark.py](benchmarks/real_chem_benchmark.py)

Benchmarks with actual chemistry data:
```bash
python examples/benchmarks/real_chem_benchmark.py
```

Uses:
- BeH₂ Hamiltonian (12 qubits, 666 terms)
- Real molecular system
- Demonstrates multi-reference character detection
- Expected entanglement handling

## Datasets (`datasets/`)

### Simple Test System
**File**: [datasets/test_hamiltonian.txt](datasets/test_hamiltonian.txt)

Minimal 2-qubit test system:
```
-1.0*ZI
-0.5*IZ
0.1*II
```

Perfect for quick tests and learning.

### H₂ Molecule Data
**Directory**: [datasets/H2_sto3g/](datasets/H2_sto3g/)

Contains:
- `H2-0.74.txt` - H₂ at equilibrium (15 terms, 4 qubits)

Single-reference system that converges cleanly.

### BeH₂ Molecule Data  
**Directory**: [datasets/BeH2ene/](datasets/BeH2ene/)

Contains:
- `sourcedata/BeH2-1.32.txt` - BeH₂ Hamiltonian (666 terms, 12 qubits)
- `run_stabilizer.py` - Calculation script
- `get_state.py` - State energy query script

**Important**: BeH₂ at R=1.32Å is a multi-reference system. The HF algorithm will correctly detect entangled states and raise an error. This demonstrates the method's limitations with strongly correlated systems.

## Integration Examples (`integrations/`)

### 8. PySCF Integration
**File**: [integrations/pyscf_integration_test.py](integrations/pyscf_integration_test.py)

PySCF quantum chemistry integration:
```bash
python examples/integrations/pyscf_integration_test.py
```

Shows:
- Converting PySCF molecules to Pauli Hamiltonians
- Integration workflow
- Full quantum chemistry pipeline

**Note**: Requires PySCF installation (may be challenging on Windows).

## Quick Start Guide

For beginners, start with these examples in order:

1. **Test the installation**:
   ```bash
   python -m stabilizer.cli run examples/datasets/test_hamiltonian.txt
   ```

2. **Try the Python API**:
   ```bash
   python examples/basic/api_demo.py
   ```

3. **Explore energy analysis**:
   ```bash
   python examples/advanced/energy_analysis_demo.py
   ```

4. **Run a real molecule**:
   ```bash
   python examples/basic/h2_real_molecule.py
   ```

5. **Test performance**:
   ```bash
   python examples/benchmarks/performance_scaling.py
   ```

## Creating Custom Hamiltonians

Format: `coefficient*PauliString`

Example (`my_system.txt`):
```
-1.0*ZI
-0.5*IZ
0.1*II
```

Pauli operators: `I` (identity), `Z`, `X`, `Y`

## Expected Behaviors

### ✅ Will Converge
- Single-reference systems
- Weakly correlated electrons
- Diagonal or near-diagonal Hamiltonians
- H₂ at equilibrium geometry

### ❌ Will Not Converge (Expected)
- Multi-reference systems (BeH₂ at stretched geometry)
- Strongly correlated electrons
- Systems with significant X/Y coupling
- Entangled ground states

When you see "Entangled state encountered" - this is **correct behavior** showing the method's theoretical limitations.

## Tips and Best Practices

1. **Start Simple**: Begin with 2-4 qubit test systems
2. **Check System Type**: Single-reference systems work best
3. **Monitor Output**: Look for "Converged!" message
4. **Use Analysis**: Understand energy contributions
5. **Benchmark First**: Run performance tests to understand timing

## Advanced Usage

For more complex scenarios:
- **UHF calculations**: See `advanced/phase2_demo.py`
- **Stability analysis**: Use `check_stability()` method
- **PySCF integration**: See `integrations/pyscf_integration_test.py`
- **Performance tuning**: Review `benchmarks/` examples

## Troubleshooting

**Error: "Entangled state encountered"**
- This is expected for multi-reference systems
- Try checking system with `check_stability()` first
- Consider using UHF if RHF is unstable

**Error: "File not found"**
- Check file path is correct
- Use absolute paths or run from project root

**Slow performance**
- Expected for 100+ qubit systems
- Check Phase 4 Rayon parallelization is enabled
- Run release build: `maturin develop --release`

## Further Reading

- [Tutorial](../docs/TUTORIAL.md) - Detailed step-by-step guide
- [API Reference](../docs/API.md) - Complete API documentation
- [Theory](../docs/THEORY.md) - Mathematical background
- [Benchmarks](../docs/BENCHMARKS.md) - Performance analysis

### 5. **benchmark.py** - Performance Testing
Compare Rust vs Python performance.
```bash
python examples/benchmark.py
```
Shows: Performance improvements, validation against legacy code

### 6. **performance_scaling.py** - Scaling Test
Test performance with different system sizes.
```bash
python examples/performance_scaling.py
```
Shows: How solver scales with system size

### 7. **error_handling.py** - Error Cases
Demonstrates error handling and edge cases.
```bash
python examples/error_handling.py
```
Shows: File not found, invalid inputs, entangled states

## Running All Examples

From the project root:
```bash
# Quick test
python examples/simple_h2.py

# API demo
python examples/api_demo.py

# State energies
python examples/state_energy_demo.py

# Performance
python examples/benchmark.py
python examples/performance_scaling.py

# Error handling
python examples/error_handling.py

# Real molecule
python examples/BeH2ene/run_stabilizer.py
```

## Example Output Formats

Most examples show:
- ⏱️ Execution time
- 🎯 Final energy
- 📊 System information
- ✅/❌ Success/error indicators

## Creating Your Own Examples

Basic template:
```python
from stabilizer import hf

# Load Hamiltonian
solver = hf('your_data.txt')

# Run solver
try:
    solver.run()
    print(f"Final energy: {solver.data[0]}")
except ValueError as e:
    print(f"Could not solve: {e}")
```

## Data File Format

Hamiltonian data files should have format:
```
<coefficient> * <pauli_string>
```

Example:
```
-1.5 * IIII
0.8 * ZIIR
-0.3 * IZII
```

Where:
- `I` = Identity
- `X` = Pauli X
- `Y` = Pauli Y  
- `Z` = Pauli Z
