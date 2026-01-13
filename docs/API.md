# Stabilizer API Documentation

Complete reference for the Stabilizer Python API.

## Core Classes

### `stabilizer.hf`

Main class for Hartree-Fock stabilizer calculations.

#### Constructor

```python
class hf:
    def __init__(self, file_path: str, unrestricted: bool = False, print_info: bool = True)
```

**Parameters:**
- `file_path` (str): Path to file containing Pauli Hamiltonian.
- `unrestricted` (bool, optional): If True, use Unrestricted Hartree-Fock (UHF). Default: False.
- `print_info` (bool, optional): Whether to print initialization info. Default: True.

#### Methods

- **`scf(max_cycle: int = 50, conv_tol: float = 1e-9)`**
  Runs the Self-Consistent Field (SCF) calculation.

- **`check_stability(internal: bool = True, external: bool = True)`**
  Performs stability analysis. Supports RHF->UHF, Internal UHF, etc.

- **`analyze_energy()`**
  Performs physical decomposition of energy components.

- **`get_energy()`**
  Returns the final ground state energy.

- **`to_disk(filename: str)`**
  Saves the calculation results to a file.

## Command Line Interface (CLI)

```bash
python stabilizer.py <file> [-u|--unrestricted] [--check]
```

- `<file>`: Path to the input Pauli Hamiltonian file.
- `-u / --unrestricted`: Enable UHF mode.
- `--check`: Automatically run stability analysis after SCF convergence.
