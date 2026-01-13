use num_complex::Complex64;
use std::fmt;

/// Pauli operator: I, X, Y, Z
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
#[repr(u8)]
pub enum Pauli {
    I = 0,
    X = 1,
    Y = 2,
    Z = 3,
}

impl Pauli {
    pub fn from_char(c: char) -> Result<Self, String> {
        match c {
            'I' => Ok(Pauli::I),
            'X' => Ok(Pauli::X),
            'Y' => Ok(Pauli::Y),
            'Z' => Ok(Pauli::Z),
            _ => Err(format!("Invalid Pauli char: {}", c)),
        }
    }

    pub fn to_char(self) -> char {
        match self {
            Pauli::I => 'I',
            Pauli::X => 'X',
            Pauli::Y => 'Y',
            Pauli::Z => 'Z',
        }
    }

    pub fn as_index(self) -> usize {
        self as usize
    }
}

impl fmt::Display for Pauli {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.to_char())
    }
}

/// A Pauli string (product of Pauli operators) with coefficient
#[derive(Debug, Clone)]
pub struct PauliString {
    pub paulis: Vec<Pauli>,
    pub coeff: Complex64,
}

impl PauliString {
    pub fn new(paulis: Vec<Pauli>, coeff: Complex64) -> Self {
        Self { paulis, coeff }
    }

    pub fn from_string(s: &str, coeff: f64) -> Result<Self, String> {
        let paulis: Result<Vec<_>, _> = s.chars().map(Pauli::from_char).collect();
        Ok(Self::new(paulis?, Complex64::new(coeff, 0.0)))
    }

    pub fn to_string(&self) -> String {
        self.paulis.iter().map(|p| p.to_char()).collect()
    }

    pub fn len(&self) -> usize {
        self.paulis.len()
    }

    pub fn is_identity(&self) -> bool {
        self.paulis.iter().all(|&p| p == Pauli::I)
    }

    /// Count non-identity operators in the string
    pub fn count_non_identity(&self) -> usize {
        self.paulis.iter().filter(|&&p| p != Pauli::I).count()
    }

    /// Get operator type classification (e.g., "ZZ", "XX", "mixed")
    pub fn get_operator_type(&self) -> String {
        if self.is_identity() {
            return "I".to_string();
        }

        let non_identity: Vec<_> = self.paulis
            .iter()
            .filter(|&&p| p != Pauli::I)
            .collect();

        if non_identity.is_empty() {
            return "I".to_string();
        }

        // Check if all non-identity operators are the same type
        let first = non_identity[0];
        let all_same = non_identity.iter().all(|&&p| p == *first);

        if all_same {
            format!("{}{}", first.to_char(), non_identity.len())
        } else {
            "mixed".to_string()
        }
    }
}

impl fmt::Display for PauliString {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{:.8} * {}", self.coeff.re, self.to_string())
    }
}
