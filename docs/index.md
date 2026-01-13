# Stabilizer

[![CI](https://github.com/MiqroEra/Stabilizer/actions/workflows/ci.yml/badge.svg)](https://github.com/MiqroEra/Stabilizer/actions/workflows/ci.yml)
[![Docs](https://github.com/MiqroEra/Stabilizer/actions/workflows/docs.yml/badge.svg)](https://miqroera.github.io/Stabilizer/)

**High-performance Hartree-Fock Stabilizer for quantum chemistry simulations.**

## Features

- 🦀 **Rust-powered backend** with Rayon parallelization for maximum performance
- 🔬 **Real quantum chemistry** support (Pauli Hamiltonian solver)
- 📊 **Scalable** to 200+ qubits with Phase 4 optimizations
- 🐍 **Pythonic API** with full Qiskit compatibility
- 🔄 **UHF Support** for open-shell systems
- 🎯 **Stability Analysis** for wave function checking
- 📖 **Comprehensive documentation** and 62 tests

## Performance

| System Size | Execution Time |
|-------------|----------------|
| 10 qubits   | ~0.87ms        |
| 50 qubits   | ~16.7ms        |
| 100 qubits  | ~117ms         |
| H₂ molecule | ~1-2ms         |

## Quick Start

```python
from stabilizer import hf

# Load a Hamiltonian and solve
solver = hf("hamiltonian.txt")
solver.run()

# Get results
print(f"Ground state energy: {solver.get_ground_state_energy()}")
print(f"Qubit states: {solver.get_states()}")

# Energy analysis
analysis = solver.analyze_energy(verbose=True)

# Check stability
is_stable, instability_type = solver.check_stability()
```

## Installation

### From Source (Recommended)

```bash
# Clone the repository
git clone https://github.com/MiqroEra/Stabilizer.git
cd Stabilizer

# Build Rust extension
cd stabilizer_core
maturin develop --release
```

### Prerequisites

- Python 3.8+
- Rust toolchain
- maturin (`pip install maturin`)

## Documentation

- [Installation Guide](INSTALLATION.md) - Detailed setup instructions
- [Tutorial](TUTORIAL.md) - Step-by-step learning guide
- [API Reference](API.md) - Complete API documentation
- [Theory Background](THEORY.md) - Mathematical foundations
- [Benchmarks](BENCHMARKS.md) - Performance analysis
- [FAQ](FAQ.md) - Frequently asked questions

## License

MIT License - see [LICENSE](https://github.com/MiqroEra/Stabilizer/blob/main/LICENSE)
