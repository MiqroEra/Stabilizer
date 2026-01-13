# Theoretical Background

Stabilizer focuses on efficient Hartree-Fock (HF) solvers combined with Wave Function Stability Analysis.

## 1. Hartree-Fock Methods

We support two main variants of HF:

### 1.1 Restricted Hartree-Fock (RHF)
- **Assumption**: Electron density is identical for alpha and beta orbitals (closed-shell).
- **Applicability**: Closed-shell molecules at equilibrium geometries.
- **Equation**: $Fc = \epsilon Sc$, where $F$ is the Fock matrix.

### 1.2 Unrestricted Hartree-Fock (UHF)
- **Assumption**: Alpha and Beta orbitals are independent.
- **Applicability**: Radicals, bond-breaking processes, and cases with broken symmetry.
- **Equations**: $F^\alpha c^\alpha = \epsilon^\alpha S c^\alpha$ and $F^\beta c^\beta = \epsilon^\beta S c^\beta$.

## 2. Wave Function Stability Analysis

Stability analysis determines if the current HF solution is a local minimum on the energy surface.

### 2.1 RHF Stability
- **RHF to UHF (Singlet to Triplet)**: Checks if allowing alpha and beta orbitals to differ lowers the energy. This often detects radical character.
- **Internal (Singlet to Singlet)**: Checks if mixing occupied and virtual orbitals within the RHF constraint lowers the energy.

### 2.2 UHF Stability
- **Internal (UHF to UHF)**: Checks if any orbital reordering or mixing lowers the UHF energy.

## 3. Numerical Implementation

### 3.1 DIIS Acceleration
Direct iteration often converges slowly. We implement **DIIS (Direct Inversion in the Iterative Subspace)**, which uses historical error vectors to predict an optimal Fock matrix for the next step.

### 3.2 Stability Matrix
Stability analysis involves calculating the electronic Hessian matrix (second derivative of energy with respect to orbital coefficients).
- A negative eigenvalue in the Hessian indicates an unstable solution.
- This is solved as a Generalized Eigenvalue Problem.

## 4. References
1. Szabo, A.; Ostlund, N. S. *Modern Quantum Chemistry*.
2. Seeger, R.; Pople, J. A. *Self-consistent molecular orbital methods. XVIII. Constraints and stability in Hartree-Fock theory*. J. Chem. Phys. 1977, 66, 3045.
