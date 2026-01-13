use crate::pauli::{Pauli, PauliString};
use crate::tree::PauliTree;
use num_complex::Complex64;
use rayon::prelude::*;

/// Spin restriction type for Hartree-Fock
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum SpinType {
    Restricted,   // RHF: α and β electrons share same spatial orbitals
    Unrestricted, // UHF: α and β electrons have independent spatial orbitals
}

impl SpinType {
    pub fn from_string(s: &str) -> Result<Self, String> {
        match s.to_uppercase().as_str() {
            "RHF" | "RESTRICTED" => Ok(SpinType::Restricted),
            "UHF" | "UNRESTRICTED" => Ok(SpinType::Unrestricted),
            _ => Err(format!("Invalid spin type: {}", s)),
        }
    }
    
    pub fn to_string(&self) -> &'static str {
        match self {
            SpinType::Restricted => "RHF",
            SpinType::Unrestricted => "UHF",
        }
    }
}

/// State of a qubit in the stabilizer formalism
#[derive(Debug, Clone)]
pub enum QubitState {
    Unknown,
    Fixed(Pauli, i8), // (operator, eigenvalue ±1)
}

impl QubitState {
    pub fn to_string(&self) -> String {
        match self {
            QubitState::Unknown => "-?-".to_string(),
            QubitState::Fixed(p, ev) => format!("{}({})", p.to_char(), ev),
        }
    }
}

/// High-performance Hartree-Fock stabilizer solver
pub struct HFSolver {
    tree: PauliTree,
    states: Vec<QubitState>,
    system_energy: f64,
    spin_type: SpinType,
    n_alpha: Option<usize>,  // Number of alpha electrons (for UHF)
    n_beta: Option<usize>,   // Number of beta electrons (for UHF)
}

impl HFSolver {
    pub fn new(operators: Vec<String>, coefficients: Vec<f64>) -> Result<Self, String> {
        Self::new_with_spin(operators, coefficients, SpinType::Restricted, None, None)
    }
    
    pub fn new_with_spin(
        operators: Vec<String>,
        coefficients: Vec<f64>,
        spin_type: SpinType,
        n_alpha: Option<usize>,
        n_beta: Option<usize>,
    ) -> Result<Self, String> {
        if operators.is_empty() {
            return Err("No operators provided".to_string());
        }
        if operators.len() != coefficients.len() {
            return Err("Operators and coefficients length mismatch".to_string());
        }

        let pauli_strings: Result<Vec<_>, _> = operators
            .iter()
            .zip(coefficients.iter())
            .map(|(op, &coeff)| PauliString::from_string(op, coeff))
            .collect();

        let pauli_strings = pauli_strings?;
        let depth = pauli_strings[0].len();
        let tree = PauliTree::from_pauli_strings(pauli_strings)?;
        
        // Get system energy (identity term)
        let identity_paulis = vec![Pauli::I; depth];
        let system_energy = tree.get_value(&identity_paulis)
            .map(|c| c.re)
            .unwrap_or(0.0);

        Ok(Self {
            tree,
            states: vec![QubitState::Unknown; depth],
            system_energy,
            spin_type,
            n_alpha,
            n_beta,
        })
    }
    
    pub fn get_spin_type(&self) -> SpinType {
        self.spin_type
    }
    
    pub fn get_electron_numbers(&self) -> (Option<usize>, Option<usize>) {
        (self.n_alpha, self.n_beta)
    }

    pub fn get_system_energy(&self) -> f64 {
        self.system_energy
    }

    pub fn get_states(&self) -> Vec<String> {
        self.states.iter().map(|s| s.to_string()).collect()
    }

    pub fn get_operators(&self) -> Vec<(String, f64)> {
        self.tree
            .to_pauli_strings()
            .into_iter()
            .map(|ps| (ps.to_string(), ps.coeff.re))
            .collect()
    }

    pub fn num_terms(&self) -> usize {
        self.tree.to_pauli_strings().len()
    }

    /// Find non-identity qubits in a Pauli string
    fn find_non_identity(&self, paulis: &[Pauli]) -> Vec<(usize, Pauli)> {
        paulis
            .iter()
            .enumerate()
            .filter_map(|(i, &p)| if p != Pauli::I { Some((i, p)) } else { None })
            .collect()
    }

    /// Set a qubit to a specific eigenstate
    pub fn set_qubit(&mut self, qbit_idx: usize, operator: Pauli, eigenvalue: i8) -> Result<(), String> {
        if qbit_idx >= self.states.len() {
            return Err(format!("Qubit index {} out of bounds", qbit_idx));
        }
        if eigenvalue != 1 && eigenvalue != -1 {
            return Err("Eigenvalue must be ±1".to_string());
        }

        println!("Setting qubit {} to {}({})", qbit_idx, operator, eigenvalue);

        self.states[qbit_idx] = QubitState::Fixed(operator, eigenvalue);
        
        // Update the tree by collapsing this qubit
        self.collapse_qubit(qbit_idx, operator, eigenvalue as f64);

        // Update system energy
        let identity_paulis = vec![Pauli::I; self.states.len()];
        self.system_energy = self.tree.get_value(&identity_paulis)
            .map(|c| c.re)
            .unwrap_or(0.0);

        Ok(())
    }

    /// Collapse the tree when a qubit is measured/fixed
    fn collapse_qubit(&mut self, qbit_idx: usize, operator: Pauli, eigenvalue: f64) {
        let all_terms = self.tree.to_pauli_strings_parallel();
        let multiplier = Complex64::new(eigenvalue, 0.0);

        // Separate terms that match the operator at qbit_idx from those that don't
        let mut to_fold = Vec::new();
        let mut to_remove = Vec::new();

        for term in &all_terms {
            let op_at_idx = term.paulis[qbit_idx];
            
            if op_at_idx == operator {
                // This term matches - fold it to identity at this position
                to_fold.push(term.paulis.clone());
            } else if op_at_idx != Pauli::I {
                // This term has a different operator - it becomes zero
                to_remove.push(term.paulis.clone());
            }
        }

        // Fold matching terms
        for paulis in to_fold {
            let mut target = paulis.clone();
            target[qbit_idx] = Pauli::I;
            
            if paulis != target {
                self.tree.fold_branch(&paulis, &target, multiplier);
            }
        }

        // Remove incompatible terms and original source terms
        for paulis in to_remove {
            self.tree.remove_branch(&paulis);
        }

        // Clean up the original paths that were folded
        for term in &all_terms {
            if term.paulis[qbit_idx] == operator {
                // Remove all non-I branches at this qubit position
                for p in [Pauli::X, Pauli::Y, Pauli::Z] {
                    let mut path = term.paulis[..=qbit_idx].to_vec();
                    if path.len() > 0 {
                        path[qbit_idx] = p;
                        self.tree.remove_branch(&path);
                    }
                }
            }
        }
    }

    /// Run the stabilizer algorithm
    pub fn run(&mut self) -> Result<(), String> {
        println!("System energy: {:.8}", self.system_energy);

        loop {
            // Check if converged using optimized check
            if self.tree.is_identity_only() {
                println!("Converged! Only identity term remains.");
                break;
            }

            // Find leading term using optimized search
            let leading_term = match self.tree.get_leading_term() {
                Some(term) => term,
                None => {
                    println!("No more non-identity terms.");
                    break;
                }
            };

            println!("Leading term: {} {:.8}", leading_term.to_string(), leading_term.coeff.re);

            // Find non-identity qubits
            let non_identity = self.find_non_identity(&leading_term.paulis);

            if non_identity.len() > 1 {
                println!("Cannot deal with entangled state! ({} qubits)", non_identity.len());
                self.print_remaining_terms();
                return Err("Entangled state encountered".to_string());
            }

            if non_identity.is_empty() {
                break;
            }

            let (qbit_idx, operator) = non_identity[0];
            // Recover true coefficient by looking up value in tree (get_leading_term only returns magnitude)
            let actual_value = self.tree.get_value(&leading_term.paulis).unwrap();
            let eigenvalue = if actual_value.re < 0.0 { 1 } else { -1 };

            self.set_qubit(qbit_idx, operator, eigenvalue)?;
            println!("System energy: {:.8}", self.system_energy);
        }

        Ok(())
    }

    /// Calculate energy for a specific computational basis state
    pub fn get_state_energy(&mut self, state_string: &str) -> Result<f64, String> {
        if state_string.len() != self.states.len() {
            return Err(format!(
                "State string length {} doesn't match system size {}",
                state_string.len(),
                self.states.len()
            ));
        }

        println!("Basic energy: {:.8}", self.system_energy);

        for (idx, ch) in state_string.chars().enumerate() {
            let eigenvalue = match ch {
                '0' => 1,
                '1' => -1,
                _ => return Err(format!("Invalid state character: {}", ch)),
            };

            self.set_qubit(idx, Pauli::Z, eigenvalue)?;
            println!("System energy: {:.8}", self.system_energy);
        }

        Ok(self.system_energy)
    }

    fn print_remaining_terms(&self) {
        let terms = self.tree.to_pauli_strings();
        println!("Remaining {} terms", terms.len());
        
        let depth = self.states.len();
        let half = depth / 2;
        
        print!("States: ");
        for s in &self.states[..half] {
            print!("{} ", s.to_string());
        }
        print!(" | ");
        for s in &self.states[half..] {
            print!("{} ", s.to_string());
        }
        println!();

        let mut sorted_terms = terms;
        sorted_terms.sort_by(|a, b| b.coeff.re.abs().partial_cmp(&a.coeff.re.abs()).unwrap());

        for term in sorted_terms.iter().take(20) {
            let op_str = term.to_string();
            println!(
                "{:15.8}\t\t{}\t\t{}",
                term.coeff.re,
                &op_str[..half],
                &op_str[half..]
            );
        }
    }

    /// Analyze Pauli operator contributions to total energy
    pub fn analyze_pauli_contributions(&self) -> Vec<(String, f64)> {
        use rustc_hash::FxHashMap;
        
        let terms = self.tree.to_pauli_strings_parallel();
        
        // Use parallel reduction would be faster for very large term lists
        let type_sums: FxHashMap<String, f64> = terms.par_iter()
            .fold(|| FxHashMap::default(), |mut acc, term| {
                let pauli_type = term.get_operator_type();
                *acc.entry(pauli_type).or_insert(0.0) += term.coeff.re;
                acc
            })
            .reduce(|| FxHashMap::default(), |mut acc1, acc2| {
                for (k, v) in acc2 {
                    *acc1.entry(k).or_insert(0.0) += v;
                }
                acc1
            });

        let mut results: Vec<_> = type_sums.into_iter().collect();
        results.sort_by(|a, b| b.1.abs().partial_cmp(&a.1.abs()).unwrap());
        results
    }

    /// Get detailed energy breakdown by number of non-identity operators
    pub fn analyze_energy_by_order(&self) -> Vec<(usize, f64, usize)> {
        use rustc_hash::FxHashMap;
        
        let terms = self.tree.to_pauli_strings_parallel();

        let order_map: FxHashMap<usize, (f64, usize)> = terms.par_iter()
            .fold(|| FxHashMap::default(), |mut acc, term| {
                let num_non_identity = term.count_non_identity();
                let entry = acc.entry(num_non_identity).or_insert((0.0, 0));
                entry.0 += term.coeff.re;
                entry.1 += 1;
                acc
            })
            .reduce(|| FxHashMap::default(), |mut acc1, acc2| {
                for (k, v) in acc2 {
                    let entry = acc1.entry(k).or_insert((0.0, 0));
                    entry.0 += v.0;
                    entry.1 += v.1;
                }
                acc1
            });

        let mut results: Vec<_> = order_map
            .into_iter()
            .map(|(order, (energy, count))| (order, energy, count))
            .collect();
        results.sort_by_key(|x| x.0);
        results
    }

    /// Get the largest contributing terms
    pub fn get_dominant_terms(&self, n: usize) -> Vec<(String, f64)> {
        let mut terms = self.tree.to_pauli_strings();
        terms.sort_by(|a, b| b.coeff.re.abs().partial_cmp(&a.coeff.re.abs()).unwrap());
        
        terms.into_iter()
            .take(n)
            .map(|ps| (ps.to_string(), ps.coeff.re))
            .collect()
    }
    
    /// Check wave function stability
    /// Returns (is_stable, instability_type)
    /// Instability types: "RHF->UHF", "internal", "external", or "stable"
    pub fn check_stability(&self) -> (bool, String) {
        // For a simple implementation, we check if there are significant
        // two-electron excitation terms that could lower the energy in UHF
        
        if self.spin_type == SpinType::Unrestricted {
            // UHF is already unrestricted, only check internal/external
            return self.check_uhf_stability();
        }
        
        // For RHF, check if breaking spin symmetry would lower energy
        self.check_rhf_to_uhf_stability()
    }
    
    fn check_rhf_to_uhf_stability(&self) -> (bool, String) {
        let terms = self.tree.to_pauli_strings_parallel();
        
        // Parallel search for max excitation
        let max_excitation_energy = terms.par_iter()
            .filter(|term| !term.is_identity())
            .filter_map(|term| {
                let excitation_order = term.paulis.iter()
                    .filter(|&&p| p != Pauli::I)
                    .count();
                
                if excitation_order == 2 || excitation_order == 4 {
                    Some(term.coeff.re.abs())
                } else {
                    None
                }
            })
            .max_by(|a, b| a.partial_cmp(b).unwrap())
            .unwrap_or(0.0);
        
        // Simple heuristic: if max excitation term is large relative to system energy
        let threshold = self.system_energy.abs() * 0.1; // 10% threshold
        
        if max_excitation_energy > threshold {
            (false, "RHF->UHF".to_string())
        } else {
            (true, "stable".to_string())
        }
    }
    
    fn check_uhf_stability(&self) -> (bool, String) {
        let terms = self.tree.to_pauli_strings_parallel();
        let threshold = self.system_energy.abs() * 0.05;

        let has_large_excitations = terms.par_iter()
            .filter(|term| !term.is_identity())
            .any(|term| term.coeff.re.abs() > threshold);
        
        if has_large_excitations {
            (false, "internal".to_string())
        } else {
            (true, "stable".to_string())
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_simple_solver() {
        let ops = vec!["III".to_string(), "XIY".to_string()];
        let coeffs = vec![1.0, 0.5];
        
        let solver = HFSolver::new(ops, coeffs);
        assert!(solver.is_ok());
    }
}
