# Installation Guide

This guide provides instructions for setting up the Stabilizer project on Windows, Linux, and macOS.

## 1. Prerequisites

### Rust Toolchain
A working Rust environment is required to compile the high-performance backend.
- Install via [rustup.rs](https://rustup.rs/).
- Ensure you have the latest stable version.

### Python Environment
- Python 3.9 or higher is recommended.
- [Conda](https://docs.conda.io/en/latest/) is recommended for environment management.

## 2. Setting Up the Environment

1. Create and activate a new conda environment:
   ```bash
   conda create -n stabilizer python=3.11
   conda activate stabilizer
   ```

2. Install build dependencies:
   ```bash
   pip install maturin numpy
   ```

## 3. Building the Project

The core logic is written in Rust and needs to be compiled as a Python extension.

1. Navigate to the core directory:
   ```bash
   cd stabilizer_core
   ```

2. Build and install in development mode:
   ```bash
   maturin develop --release
   ```
   *Note: Using `--release` is highly recommended for performance benchmarks.*

## 4. Platform Specific Notes

### Windows
- Ensure you have **Visual Studio Build Tools** installed (C++ build tools).
- If using WSL2, follow the Linux instructions.

### Linux
- Ensure you have standard build essentials (gcc, make, etc.).
- On Ubuntu/Debian: `sudo apt install build-essential`.

## 5. Verification

Verify the installation by running the test suite:
```bash
python -m pytest tests/
```
All 62 tests should pass (including core functionality, Rust backend, and performance tests).
