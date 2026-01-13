# Development Guide

Welcome to the Stabilizer project! This guide explains the project architecture and development workflow.

## 1. Project Architecture

The project combines Python's ease of use with Rust's high performance:

- **`stabilizer/` (Python Frontend)**:
  - User-friendly API (`hf` class).
  - Command Line Interface (CLI).
  - Integration with third-party libraries like PySCF.
- **`stabilizer_core/` (Rust Backend)**:
  - Core numerical computation logic.
  - `solver.rs`: Hartree-Fock solver (RHF/UHF).
  - `tree.rs`: Efficient operator storage (PauliTree).
  - `lib.rs`: Python bindings using PyO3.

## 2. Development Workflow

### 2.1 Modifying Rust Code
After changing files in `stabilizer_core/src/`, re-run:
```bash
cd stabilizer_core
maturin develop
```

### 2.2 Extending Python Functionality
Add new methods to the `hf` class in `stabilizer/stabilizer.py`. If the feature requires heavy computation, implement it in Rust first.

## 3. Testing Standards

We use `pytest` for automated testing.

- **Path**: All tests are located in `tests/`.
- **Requirements**:
  - New features must include unit tests.
  - All existing tests must pass before submission.
  - Be careful with "entangled states" when testing with the BeH2 molecule.

Run all tests:
```bash
python -m pytest tests/
```

## 4. Coding Style

- **Python**: Follow PEP 8. Use `black` or `ruff` for formatting.
- **Rust**: Follow standard Rust idioms. Use `cargo fmt`.

## 5. Adding New Features

To add a new analysis method:
1. Implement the logic in `stabilizer_core/src/solver.rs`.
2. Expose the method to Python in `stabilizer_core/src/lib.rs`.
3. Wrap the interface in the `hf` class in `stabilizer/stabilizer.py`.
4. Add a test case in `tests/`.
