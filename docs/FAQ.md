# Frequently Asked Questions (FAQ)

## 1. Installation & Environment

### Q: I get an error about "Rust backend not available" even after installing the package.
**A**: This usually means the Rust extension was not compiled correctly or the environment is not picking up the built package. Ensure you run `maturin develop --release` inside the `stabilizer_core` directory and that you are using the same Python environment where you ran the command.

### Q: Why do I need MKL?
**A**: Stabilizer uses Intel MKL for high-performance linear algebra operations in the Rust backend. If you are on Windows, ensure the MKL libraries are in your PATH or provided by your Conda environment.

## 2. Computational Issues

### Q: What is the "Entangled State Exception" in BeH2 calculations?
**A**: For certain geometries or spin symmetries in BeH2, the system may fall into an entangled state that cannot be represented as a single-reference Hartree-Fock product state. Our solver is strictly for single-reference HF; if this happens, the code will raise a specialized exception. Generally, this indicates that the system requires multi-reference methods (like CASSCF).

### Q: My SCF calculation is not converging. What should I do?
**A**: 
1. **Try UHF**: If you are using RHF, the system might have a triplet ground state or broken symmetry. Switch to `unrestricted=True`.
2. **Adjust DIIS**: Ensure DIIS is enabled (it is by default). For very difficult systems, you might need to increase `max_cycle`.
3. **Change Tolerance**: If you only need a rough energy, try relaxing `conv_tol`.

## 3. Stability Analysis

### Q: The stability check says "External Instability Found". What does this mean?
**A**: It means your current RHF solution is not the lowest energy state possible. Specifically, it suggests that a UHF solution (breaking spin symmetry) would result in a lower total energy. You should rerun your calculation with `unrestricted=True`.

### Q: Does stability analysis guarantee I found the Global Minimum?
**A**: No. It only guarantees that you are in a **local** minimum (the Hessian is positive definite). There might still be other local minima with lower energy elsewhere on the potential energy surface.
