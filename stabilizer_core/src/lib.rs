mod pauli;
mod tree;
mod solver;

use pyo3::prelude::*;
use pyo3::exceptions::PyValueError;
use solver::{HFSolver, SpinType};

#[pyclass]
struct PyHFSolver {
    solver: HFSolver,
}

#[pymethods]
impl PyHFSolver {
    #[new]
    #[pyo3(signature = (operators, coefficients, spin_type=None, n_alpha=None, n_beta=None))]
    fn new(
        operators: Vec<String>,
        coefficients: Vec<f64>,
        spin_type: Option<String>,
        n_alpha: Option<usize>,
        n_beta: Option<usize>,
    ) -> PyResult<Self> {
        let st = if let Some(s) = spin_type {
            SpinType::from_string(&s).map_err(|e| PyValueError::new_err(e))?
        } else {
            SpinType::Restricted
        };
        
        let solver = HFSolver::new_with_spin(operators, coefficients, st, n_alpha, n_beta)
            .map_err(|e| PyValueError::new_err(e))?;
        Ok(Self { solver })
    }

    fn run(&mut self) -> PyResult<()> {
        self.solver.run().map_err(|e| PyValueError::new_err(e))
    }

    fn get_system_energy(&self) -> f64 {
        self.solver.get_system_energy()
    }

    fn get_states(&self) -> Vec<String> {
        self.solver.get_states()
    }

    fn get_operators(&self) -> Vec<(String, f64)> {
        self.solver.get_operators()
    }

    fn num_terms(&self) -> usize {
        self.solver.num_terms()
    }

    fn get_state_energy(&mut self, state_string: String) -> PyResult<f64> {
        self.solver
            .get_state_energy(&state_string)
            .map_err(|e| PyValueError::new_err(e))
    }

    fn set_qubit(&mut self, qbit_idx: usize, operator: String, eigenvalue: i8) -> PyResult<()> {
        let op = match operator.as_str() {
            "I" => pauli::Pauli::I,
            "X" => pauli::Pauli::X,
            "Y" => pauli::Pauli::Y,
            "Z" => pauli::Pauli::Z,
            _ => return Err(PyValueError::new_err(format!("Invalid operator: {}", operator))),
        };
        
        self.solver
            .set_qubit(qbit_idx, op, eigenvalue)
            .map_err(|e| PyValueError::new_err(e))
    }

    /// Analyze Pauli operator contributions to total energy
    fn analyze_pauli_contributions(&self) -> Vec<(String, f64)> {
        self.solver.analyze_pauli_contributions()
    }

    /// Get detailed energy breakdown by number of non-identity operators
    fn analyze_energy_by_order(&self) -> Vec<(usize, f64, usize)> {
        self.solver.analyze_energy_by_order()
    }

    /// Get the largest contributing terms
    fn get_dominant_terms(&self, n: usize) -> Vec<(String, f64)> {
        self.solver.get_dominant_terms(n)
    }
    
    /// Check wave function stability
    /// Returns (is_stable, instability_type)
    fn check_stability(&self) -> (bool, String) {
        self.solver.check_stability()
    }
    
    /// Get spin type (RHF or UHF)
    fn get_spin_type(&self) -> String {
        self.solver.get_spin_type().to_string().to_string()
    }
    
    /// Get electron numbers for UHF (returns None for RHF)
    fn get_electron_numbers(&self) -> (Option<usize>, Option<usize>) {
        self.solver.get_electron_numbers()
    }
}

#[pymodule]
fn stabilizer_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<PyHFSolver>()?;
    Ok(())
}
