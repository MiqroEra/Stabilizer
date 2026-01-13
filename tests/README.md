# Testing Documentation

This directory contains comprehensive tests for the Stabilizer HF solver.

## Test Suite Overview

**Total: 62 tests** across 5 test modules, all passing ✅

| Module | Tests | Description |
|--------|-------|-------------|
| `test_basic.py` | 11 | Basic functionality, energy analysis, properties |
| `test_cli.py` | 7 | Command-line interface tests |
| `test_core.py` | 25 | Core solver comprehensive tests |
| `test_phase2.py` | 14 | UHF and stability analysis |
| `test_rust_backend.py` | 9 | Rust backend and performance |

## Test Infrastructure

### Configuration Files

- **`pytest.ini`**: Pytest configuration with logging setup
  - Test discovery patterns
  - Logging levels (INFO to console, DEBUG to file)
  - Test markers definition
  
- **`conftest.py`**: Shared fixtures and hooks
  - Path fixtures (project_root, examples_dir, datasets_dir)
  - Hamiltonian fixtures (2-qubit, 4-qubit, diagonal, entangled)
  - Solver fixtures
  - Logging hooks for test execution tracking

- **`run_tests.py`**: Convenient test runner
  - HTML report generation
  - Coverage analysis
  - Quick test mode (skip slow tests)

### Test Logs

- **Console**: INFO level, real-time test progress
- **File**: `tests/logs/test_run.log`, DEBUG level, detailed execution
- **HTML Report**: `test_report.html` (when using `--html`)

## Running Tests

### Basic Usage

```bash
# Run all tests
pytest tests/ -v

# Or use the test runner
python run_tests.py
```

### Advanced Options

```bash
# Generate HTML report
python run_tests.py --html

# Skip slow performance tests
python run_tests.py --quick

# Run with coverage
python run_tests.py --coverage

# Run specific test module
pytest tests/test_core.py -v

# Run specific test class
pytest tests/test_core.py::TestSolverInitialization -v

# Run specific test
pytest tests/test_core.py::TestSolverInitialization::test_init_from_file -v

# Run tests matching pattern
pytest tests/ -k "energy" -v

# Run tests with specific marker
pytest tests/ -m "real_chem" -v
pytest tests/ -m "not slow" -v
```

## Test Modules

### test_basic.py (11 tests)

**Purpose**: Basic functionality and energy analysis

**Test Classes**:
- `TestBasicFunctionality`: Core operations
- `TestEnergyAnalysis`: Energy decomposition
- `TestErrorHandling`: Error cases
- `TestProperties`: Solver properties

**Example**:
```python
def test_simple_hamiltonian():
    solver = hf('test.txt')
    solver.run()
    assert solver.get_ground_state_energy() < 0
```

### test_cli.py (7 tests)

**Purpose**: Command-line interface testing

**Test Class**: `TestCLI`

**Covers**:
- `run` command
- `analyze` command
- JSON output
- Timing mode
- Error handling

**Example**:
```python
def test_run_command():
    result = subprocess.run([
        sys.executable, '-m', 'stabilizer.cli',
        'run', 'input.txt'
    ], capture_output=True)
    assert result.returncode == 0
```

### test_core.py (25 tests)

**Purpose**: Comprehensive core solver testing

**Test Classes**:
- `TestSolverInitialization` (3 tests): Initialization and setup
- `TestHamiltonianParsing` (4 tests): File format parsing
- `TestGroundStateCalculation` (4 tests): Solving algorithms
- `TestEnergyComputation` (2 tests): Energy calculations
- `TestEnergyAnalysis` (4 tests): Analysis methods
- `TestErrorHandling` (3 tests): Edge cases
- `TestRealChemistry` (2 tests): H₂ and BeH₂ molecules
- `TestPerformance` (1 test): Large system performance

**Example**:
```python
@pytest.mark.real_chem
def test_h2_molecule(h2_data_file):
    solver = hf(h2_data_file)
    solver.run()
    assert all(s in ['Z(1)', 'Z(-1)'] for s in solver.get_states())
```

### test_phase2.py (14 tests)

**Purpose**: UHF and stability analysis (Phase 2 features)

**Test Classes**:
- `TestUHFBasics` (4 tests): UHF initialization and runs
- `TestStabilityAnalysis` (3 tests): Stability checking
- `TestPhase2Integration` (3 tests): Workflow integration
- `TestErrorHandling` (4 tests): Phase 2 error cases

**Example**:
```python
def test_uhf_initialization(beh2_data_file):
    solver = hf(beh2_data_file, unrestricted=True, 
                n_alpha=6, n_beta=6)
    assert solver.get_spin_type() == "UHF"
```

### test_rust_backend.py (9 tests)

**Purpose**: Rust backend direct testing and performance

**Test Classes**:
- `TestRustBackend` (5 tests): Direct Rust interface
- `TestRustPerformance` (4 tests): Scaling and parallelization

**Example**:
```python
@pytest.mark.slow
def test_scaling_100_qubits():
    # Tests 100-qubit system performance
    assert total_time < 5.0  # Should complete in <5s
```

## Test Markers

Use markers to selectively run tests:

```python
@pytest.mark.slow           # Long-running performance tests
@pytest.mark.integration    # Integration tests
@pytest.mark.rust           # Rust backend tests
@pytest.mark.real_chem      # Real chemistry data tests
```

Run specific markers:
```bash
pytest -m "real_chem" -v      # Only real chemistry tests
pytest -m "not slow" -v       # Skip slow tests
pytest -m "rust and slow" -v  # Rust performance tests
```

## Fixtures

### Path Fixtures
- `project_root`: Project root directory
- `examples_dir`: Examples directory
- `datasets_dir`: Datasets directory
- `beh2_data_file`: BeH₂ Hamiltonian file
- `h2_data_file`: H₂ Hamiltonian file
- `simple_test_file`: Test Hamiltonian file

### Hamiltonian Fixtures
- `simple_2qubit_hamiltonian`: Temporary 2-qubit system
- `simple_4qubit_hamiltonian`: Temporary 4-qubit system
- `diagonal_hamiltonian`: Diagonal (Z-only) Hamiltonian
- `entangled_hamiltonian`: System with entanglement

### Solver Fixtures
- `solver_2qubit`: Pre-initialized 2-qubit solver
- `solver_4qubit`: Pre-initialized 4-qubit solver

### Utility Fixtures
- `assert_energy_close`: Helper for energy comparisons

## Continuous Integration

### GitHub Actions Workflows

**`.github/workflows/ci.yml`**: Multi-platform testing
- Platforms: Ubuntu, Windows, macOS
- Python versions: 3.9, 3.10, 3.11, 3.12
- Builds Rust backend
- Runs all 62 tests

**`.github/workflows/docs.yml`**: Documentation deployment
- Builds MkDocs site
- Deploys to GitHub Pages
- Runs on push to main branch

### Local CI Simulation

```bash
# Simulate CI locally
pytest tests/ -v --tb=short

# Test multiple Python versions (if using tox)
tox
```

## Performance Expectations

| Test Type | Expected Time |
|-----------|---------------|
| Unit tests (basic) | <1s |
| CLI tests | 1-3s each |
| Core tests | 1-5s total |
| Phase 2 tests | 1-3s total |
| Rust performance tests | 5-10s total |
| **Full suite (62 tests)** | **~30-40s** |

## Test Coverage

Current coverage areas:
- ✅ Solver initialization
- ✅ Hamiltonian parsing
- ✅ Ground state calculation
- ✅ Energy computation
- ✅ Energy analysis
- ✅ CLI commands
- ✅ UHF features
- ✅ Stability analysis
- ✅ Rust backend
- ✅ Performance scaling
- ✅ Error handling
- ✅ Real chemistry examples

## Writing New Tests

### Template

```python
import pytest
from stabilizer import hf

class TestMyFeature:
    """Test my new feature."""
    
    def test_basic_functionality(self, simple_2qubit_hamiltonian):
        """Test basic operation."""
        solver = hf(simple_2qubit_hamiltonian)
        solver.run()
        # Assertions here
        
    @pytest.mark.slow
    def test_performance(self):
        """Performance test."""
        # Performance testing
```

### Best Practices

1. **Use fixtures**: Reuse existing fixtures for Hamiltonians and solvers
2. **Mark appropriately**: Use `@pytest.mark.slow` for long tests
3. **Log important info**: Use `logger.info()` for debugging
4. **Clean up**: Fixtures handle cleanup automatically
5. **Descriptive names**: Test names should explain what they test
6. **One concept per test**: Keep tests focused

## Debugging Failed Tests

```bash
# Run with verbose output
pytest tests/test_core.py::test_name -vv

# Show local variables on failure
pytest tests/test_core.py::test_name -l

# Enter debugger on failure
pytest tests/test_core.py::test_name --pdb

# Show print statements
pytest tests/test_core.py::test_name -s

# Check logs
cat tests/logs/test_run.log
```

## Test Reports

After running tests with `--html`:
1. Open `test_report.html` in browser
2. View test duration, results, logs
3. Inspect failed tests details
4. Check system information

## Contributing Tests

When adding new features:
1. Write tests first (TDD)
2. Ensure all tests pass
3. Add test documentation
4. Update this README if needed
5. Run full test suite before PR

---

For more information:
- [Development Guide](../docs/DEVELOPMENT.md)
- [Contributing Guidelines](../CONTRIBUTING.md)
- [CI/CD Workflows](../.github/workflows/)
