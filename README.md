# Stabilizer

[![CI](https://github.com/MiqroEra/Stabilizer/actions/workflows/ci.yml/badge.svg)](https://github.com/MiqroEra/Stabilizer/actions/workflows/ci.yml)
[![Docs](https://github.com/MiqroEra/Stabilizer/actions/workflows/docs.yml/badge.svg)](https://github.com/MiqroEra/Stabilizer/actions/workflows/docs.yml)

![Stabilizer](assert/main_image.png)

A high-performance tool for finding and sorting Hartree-Fock stabilizers with **Rust backend**.

## Features

- 🦀 **High Performance**: Rust-powered backend with Rayon parallelization
- ⚡ **Optimized Speed**: Phase 4 optimizations provide 100-qubit solving in ~190ms
- 🌲 **Efficient Algorithm**: Quaternary tree structure achieves O(log₄N) complexity
- 🐍 **Python Interface**: Simple, clean API with full Qiskit compatibility
- 📦 **Easy Install**: One-command setup with maturin
- 🔬 **Energy Analysis**: Comprehensive Pauli operator decomposition and energy breakdown
- 💻 **CLI Tool**: Command-line interface for batch processing and automation
- 🔌 **PySCF Integration**: Quantum chemistry workflow integration
- 🔄 **UHF Support**: Unrestricted Hartree-Fock for open-shell systems
- 🎯 **Stability Analysis**: Automatic wave function stability checking
- 📚 **Comprehensive Testing**: 62 tests with detailed logging and HTML reports
- 📖 **Full Documentation**: MkDocs site with CI/CD deployment

## Documentation

📖 **[Full Documentation](https://miqroera.github.io/Stabilizer/)** (MkDocs site)

For more detailed information, please refer to:
- [Installation Guide](docs/INSTALLATION.md) - Get up and running on Windows, Linux, or macOS.
- [Tutorial](docs/TUTORIAL.md) - Learn the basic workflows.
- [API Reference](docs/API.md) - Full parameter and method library.
- [Development Guide](docs/DEVELOPMENT.md) - Architecture and contribution details.
- [Theory Background](docs/THEORY.md) - Math behind RHF/UHF and Stability analysis.
- [Benchmarks](docs/BENCHMARKS.md) - Performance metrics and scaling tests.
- [FAQ](docs/FAQ.md) - Frequently asked questions.

## Performance

**Phase 4 Optimization Results** (Rayon parallelization):

| System Size | Execution Time | Notes |
|-------------|----------------|-------|
| 10 qubits   | ~0.87ms        | Simple diagonal system |
| 50 qubits   | ~16.7ms        | 51 Pauli terms |
| 100 qubits  | ~117ms         | 101 Pauli terms, parallel |
| H₂ molecule | ~1-2ms         | 4 qubits, 15 terms (real chemistry) |

**Legacy Comparison**:
- Pure Python: ~18.7ms (BeH₂)
- Rust Backend (Phase 1): ~6.6ms (2.8x speedup)
- Rust + Rayon (Phase 4): ~0.87ms for 10-qubit (17x improvement)

## Installation

### Prerequisites
```bash
# Install Rust toolchain (if not already installed)
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Install maturin
pip install maturin
```

### Build and Install
```bash
# Clone the repository
git clone https://github.com/MiqroEra/Stabilizer.git
cd Stabilizer

# Build Rust extension
cd stabilizer_core
maturin develop --release

# Or build wheel for distribution
maturin build --release
```

## Usage

### Basic Usage

```python
from stabilizer import hf

# Load from file
solver = hf('./examples/test_hamiltonian.txt')

# Run the stabilizer algorithm
solver.run()

# Get results
energy = solver.get_ground_state_energy()
states = solver.get_states()
print(f"Ground state energy: {energy:.10f} Ha")
print(f"Stabilizer states: {states}")

# Or check specific state energy
energy = solver.get_state_energy('01')
print(f"State energy: {energy:.8f}")
```

### Energy Analysis

```python
# Comprehensive energy analysis
analysis = solver.analyze_energy(verbose=True)

# Analyze by Pauli operator type (I, Z, X, Y, mixed)
pauli_analysis = solver.analyze_pauli_contributions()
for pauli_type, energy in pauli_analysis.items():
    print(f"{pauli_type}: {energy:.6f} Ha")

# Analyze by operator order (number of non-identity operators)
order_analysis = solver.analyze_energy_by_order()
for order, (energy, count) in order_analysis.items():
    print(f"Order {order}: {energy:.6f} Ha ({count} terms)")

# Get dominant terms
dominant = solver.get_dominant_terms(n=10)
for pauli_stenergy_analysis_demo.py` - Energy decomposition analysis
- `examples/cli_demo.py` - Command-line interface examples
- `examples/benchmark.py` - Performance comparison

For detailed API documentation, see [docs/API.md](docs/API.md).
    print(f"{pauli_str}: {coeff:.8f}")
```

### Command-Line Interface

```bash
# Run calculation
python -m stabilizer.cli run input.txt

# With options
python -m stabilizer.cli run input.txt --timing --output results.json

# Analyze system
python -m stabilizer.cli analyze input.txt --verbose

# Show all options
python -m stabilizer.cli --help
```

### Phase 2: UHF and Stability Analysis

```python
from stabilizer import hf

# Check RHF stability
solver = hf('./examples/molecule.txt')
solver.run()
is_stable, inst_type = solver.check_stability(verbose=True)

if not is_stable and inst_type == "RHF->UHF":
    # Try UHF
    solver_uhf = hf('./examples/molecule.txt', 
                    unrestricted=True,
                    n_alpha=6, n_beta=6)
    solver_uhf.run()
    print(f"UHF Energy: {solver_uhf.get_ground_state_energy():.6f} Ha")

# Open-shell systems (e.g., O₂ molecule)
o2_solver = hf('./data/O2.txt', unrestricted=True, n_alpha=8, n_beta=8)
o2_solver.run()
```

### From Qiskit
```python
from qiskit.quantum_info import SparsePauliOp
from stabilizer import hf

# Create Qiskit operator
pauli_op = SparsePauliOp.from_list([("II", 1), ("IZ", 2), ("ZI", 3)])

# Use with stabilizer
solver = hf(pauli_op)
solver.run()
```

## How It Works

The Pauli operators are stored in a quaternary tree structure (analogous to binary tree but with 4 branches: I, X, Y, Z). When a stabilizer is found, the number of terms decreases as log₄N, making the algorithm highly efficient.

### Current Limitations
- Cannot handle entangled states (algorithm limitation)
- Only core and vacuum orbitals can be filled

## Examples

See the `examples/` directory for organized examples:

### Basic Examples
- `examples/basic/api_demo.py` - Basic API usage
- `examples/basic/cli_demo.py` - Command-line interface
- `examples/basic/h2_real_molecule.py` - Real H₂ molecule calculation

### Advanced Examples
- `examples/advanced/energy_analysis_demo.py` - Energy decomposition
- `examples/advanced/phase2_demo.py` - UHF and stability analysis

### Benchmarks
- `examples/benchmarks/performance_scaling.py` - Scaling tests (10-200 qubits)
- `examples/benchmarks/real_chem_benchmark.py` - Real chemistry benchmarks

### Datasets
- `examples/datasets/BeH2ene/` - BeH₂ Hamiltonian data
- `examples/datasets/H2_sto3g/` - H₂ molecule data
- `examples/datasets/test_hamiltonian.txt` - Simple test system

### Integrations
- `examples/integrations/pyscf_integration_test.py` - PySCF workflow

## Project Structure

```
Stabilizer/
├── stabilizer_core/       # Rust backend with Rayon parallelization
│   ├── src/
│   │   ├── lib.rs        # Python bindings (PyO3)
│   │   ├── hf_solver.rs  # Core HF algorithm
│   │   └── stability.rs  # Stability analysis
│   ├── Cargo.toml        # Rust dependencies
│   └── pyproject.toml    # Python build config
├── stabilizer/            # Python package
│   ├── __init__.py       # Package initialization
│   ├── stabilizer.py     # Main interface (hf class)
│   ├── pyscf_interface.py # PySCF integration
│   └── cli.py            # Command-line tool
├── tests/                 # Comprehensive test suite (62 tests)
│   ├── conftest.py       # Pytest fixtures and logging
│   ├── test_basic.py     # Basic functionality (11 tests)
│   ├── test_cli.py       # CLI tests (7 tests)
│   ├── test_core.py      # Core solver tests (25 tests)
│   ├── test_phase2.py    # UHF/stability tests (14 tests)
│   └── test_rust_backend.py # Rust performance tests (9 tests)
├── examples/              # Organized examples
│   ├── basic/            # Basic usage examples
│   ├── advanced/         # Advanced features
│   ├── benchmarks/       # Performance tests
│   ├── datasets/         # Hamiltonian data files
│   └── integrations/     # External tool integrations
├── docs/                  # MkDocs documentation
│   ├── index.md          # Documentation home
│   ├── TUTORIAL.md       # Step-by-step guide
│   ├── API.md            # API reference
│   ├── INSTALLATION.md   # Installation guide
│   ├── DEVELOPMENT.md    # Development guide
│   ├── THEORY.md         # Theoretical background
│   ├── BENCHMARKS.md     # Performance benchmarks
│   └── FAQ.md            # Frequently asked questions
├── .github/workflows/     # CI/CD pipelines
│   ├── ci.yml            # Multi-platform testing
│   └── docs.yml          # Documentation deployment
├── mkdocs.yml            # MkDocs configuration
├── pytest.ini            # Pytest configuration with logging
├── run_tests.py          # Test runner with HTML reports
├── CHANGELOG.md          # Version history
└── README.md             # This file
```

## Development

### Running Tests

**Comprehensive Test Suite** (62 tests total):

```bash
# Run all tests with HTML report
python run_tests.py --html

# Quick tests (skip slow performance tests)
python run_tests.py --quick

# With coverage analysis
python run_tests.py --coverage

# Direct pytest
pytest tests/ -v

# Specific test modules
pytest tests/test_core.py -v          # Core solver tests (25 tests)
pytest tests/test_rust_backend.py -v  # Rust performance tests (9 tests)
pytest tests/test_phase2.py -v        # UHF/stability tests (14 tests)

# Quick functional test
python -m stabilizer.cli run examples/datasets/test_hamiltonian.txt

# Performance benchmarks
python examples/benchmarks/performance_scaling.py
python examples/benchmarks/real_chem_benchmark.py
```

**Test Logs and Reports**:
- Detailed log: `tests/logs/test_run.log`
- HTML report: `test_report.html`

### Building for Development
```bash
cd stabilizer_core
maturin develop  # Debug build (faster compilation)
```

### Building for Release
```bash
cd stabilizer_core
maturin build --release  # Optimized build
```

## Technical Details

### Rust Backend (Phase 4 Optimized)
- **PyO3** for seamless Python bindings
- **Rayon** for parallel iteration and multi-threading
- **Box-based tree nodes** for efficient memory management
- **Complex64** for numerical stability
- **LLVM optimizations** in release mode
- **Parallel find_leading_term** for performance

### Testing Infrastructure
- **pytest** with comprehensive fixtures
- **Detailed logging** (DEBUG to file, INFO to console)
- **HTML reports** with pytest-html
- **62 tests** covering all features
- **CI/CD** on Ubuntu, Windows, macOS (Python 3.9-3.12)

### Documentation
- **MkDocs Material** theme
- **MathJax** for equation rendering
- **GitHub Pages** deployment
- **Automated CI/CD** pipeline

See [CHANGELOG.md](CHANGELOG.md) for detailed version history.
## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Completed Features ✅
- [x] Rust backend with PyO3
- [x] UHF support for open-shell systems
- [x] Stability analysis
- [x] Rayon parallelization (Phase 4)
- [x] Comprehensive testing (62 tests)
- [x] MkDocs documentation
- [x] CI/CD pipeline
- [x] Energy analysis tools
- [x] CLI interface

### Future Improvements
- [ ] Support for entangled states (algorithmic challenge)
- [ ] SIMD optimizations
- [ ] GPU acceleration
- [ ] ROHF and MP2 support
- [ ] Interactive visualization tools
- [ ] Additional quantum chemistry integrations

## Citation

If you use this tool in your research, please cite the original repository.
