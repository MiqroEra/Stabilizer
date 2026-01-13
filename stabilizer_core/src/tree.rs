use crate::pauli::{Pauli, PauliString};
use num_complex::Complex64;
use rustc_hash::FxHashMap;
use std::collections::VecDeque;
use rayon::prelude::*;

/// Node in the quaternary tree structure
#[derive(Debug, Clone)]
pub struct TreeNode {
    // Children for I, X, Y, Z branches
    children: [Option<Box<TreeNode>>; 4],
    // Coefficient if this is a leaf node
    value: Option<Complex64>,
}

impl TreeNode {
    pub fn new() -> Self {
        Self {
            children: [None, None, None, None],
            value: None,
        }
    }

    pub fn is_leaf(&self) -> bool {
        self.children.iter().all(|c| c.is_none())
    }

    pub fn has_value(&self) -> bool {
        self.value.is_some()
    }

    pub fn get_child(&self, pauli: Pauli) -> Option<&TreeNode> {
        self.children[pauli.as_index()].as_deref()
    }

    pub fn get_child_mut(&mut self, pauli: Pauli) -> Option<&mut TreeNode> {
        self.children[pauli.as_index()].as_deref_mut()
    }

    pub fn ensure_child(&mut self, pauli: Pauli) -> &mut TreeNode {
        let idx = pauli.as_index();
        if self.children[idx].is_none() {
            self.children[idx] = Some(Box::new(TreeNode::new()));
        }
        self.children[idx].as_deref_mut().unwrap()
    }

    pub fn remove_child(&mut self, pauli: Pauli) {
        self.children[pauli.as_index()] = None;
    }

    pub fn multiply_all(&mut self, factor: Complex64) {
        if let Some(ref mut v) = self.value {
            *v *= factor;
        }
        for child in &mut self.children {
            if let Some(c) = child {
                c.multiply_all(factor);
            }
        }
    }
}

/// High-performance quaternary tree for Pauli operators
pub struct PauliTree {
    root: TreeNode,
    depth: usize,
}

impl PauliTree {
    pub fn new(depth: usize) -> Self {
        Self {
            root: TreeNode::new(),
            depth,
        }
    }

    pub fn from_pauli_strings(strings: Vec<PauliString>) -> Result<Self, String> {
        if strings.is_empty() {
            return Err("Empty Pauli strings".to_string());
        }

        let depth = strings[0].len();
        let mut tree = Self::new(depth);

        for ps in strings {
            if ps.len() != depth {
                return Err(format!(
                    "Inconsistent length: expected {}, got {}",
                    depth,
                    ps.len()
                ));
            }
            tree.insert(&ps.paulis, ps.coeff);
        }

        Ok(tree)
    }

    pub fn insert(&mut self, paulis: &[Pauli], coeff: Complex64) {
        let mut node = &mut self.root;
        for &p in paulis {
            node = node.ensure_child(p);
        }
        node.value = Some(coeff);
    }

    pub fn get_value(&self, paulis: &[Pauli]) -> Option<Complex64> {
        let mut node = &self.root;
        for &p in paulis {
            node = node.get_child(p)?;
        }
        node.value
    }

    pub fn exists(&self, paulis: &[Pauli]) -> bool {
        let mut node = &self.root;
        for &p in paulis {
            match node.get_child(p) {
                Some(n) => node = n,
                None => return false,
            }
        }
        true
    }

    /// Get node at path (mutable)
    fn get_node_mut(&mut self, paulis: &[Pauli]) -> Option<&mut TreeNode> {
        let mut node = &mut self.root;
        for &p in paulis {
            node = node.get_child_mut(p)?;
        }
        Some(node)
    }

    /// Fold one branch into another with multiplier
    pub fn fold_branch(&mut self, from_path: &[Pauli], to_path: &[Pauli], multiplier: Complex64) {
        // This is tricky - we need to merge trees
        // For now, implement a simplified version that works node by node
        self.fold_recursive(from_path, to_path, multiplier, 0);
    }

    fn fold_recursive(&mut self, from_path: &[Pauli], to_path: &[Pauli], multiplier: Complex64, level: usize) {
        // Get all descendants of from_path and add them to to_path
        let descendants = self.collect_descendants(from_path);
        
        for (suffix, coeff) in descendants {
            let mut full_path = to_path.to_vec();
            full_path.extend_from_slice(&suffix);
            
            // Insert or add to existing
            let existing = self.get_value(&full_path);
            let new_coeff = existing.unwrap_or(Complex64::new(0.0, 0.0)) + coeff * multiplier;
            self.insert(&full_path, new_coeff);
        }
    }

    fn collect_descendants(&self, path: &[Pauli]) -> Vec<(Vec<Pauli>, Complex64)> {
        let mut result = Vec::new();
        
        // Navigate to the node
        let mut node = &self.root;
        for &p in path {
            match node.get_child(p) {
                Some(n) => node = n,
                None => return result,
            }
        }

        // BFS to collect all descendants
        let mut queue = VecDeque::new();
        queue.push_back((Vec::new(), node));

        while let Some((curr_path, curr_node)) = queue.pop_front() {
            if let Some(val) = curr_node.value {
                result.push((curr_path.clone(), val));
            }

            for pauli in [Pauli::I, Pauli::X, Pauli::Y, Pauli::Z] {
                if let Some(child) = curr_node.get_child(pauli) {
                    let mut new_path = curr_path.clone();
                    new_path.push(pauli);
                    queue.push_back((new_path, child));
                }
            }
        }

        result
    }

    /// Remove a branch from the tree
    pub fn remove_branch(&mut self, paulis: &[Pauli]) {
        if paulis.is_empty() {
            return;
        }

        let parent_path = &paulis[..paulis.len() - 1];
        let last = paulis[paulis.len() - 1];

        if parent_path.is_empty() {
            self.root.remove_child(last);
        } else if let Some(parent) = self.get_node_mut(parent_path) {
            parent.remove_child(last);
        }
    }

    /// Get all Pauli strings in the tree
    pub fn to_pauli_strings(&self) -> Vec<PauliString> {
        let mut result = Vec::new();
        self.collect_recursive(&self.root, Vec::new(), &mut result);
        result
    }

    fn collect_recursive(&self, node: &TreeNode, path: Vec<Pauli>, result: &mut Vec<PauliString>) {
        if let Some(coeff) = node.value {
            result.push(PauliString::new(path.clone(), coeff));
        }

        for pauli in [Pauli::I, Pauli::X, Pauli::Y, Pauli::Z] {
            if let Some(child) = node.get_child(pauli) {
                let mut new_path = path.clone();
                new_path.push(pauli);
                self.collect_recursive(child, new_path, result);
            }
        }
    }

    pub fn depth(&self) -> usize {
        self.depth
    }

    /// Optimized search for leading term (non-identity term with largest absolute coefficient)
    pub fn get_leading_term(&self) -> Option<PauliString> {
        let mut max_coeff = 0.0;
        let mut best_path = None;

        self.find_max_recursive(&self.root, Vec::new(), &mut max_coeff, &mut best_path);

        best_path.map(|path| PauliString::new(path, Complex64::new(max_coeff, 0.0)))
    }

    fn find_max_recursive(&self, node: &TreeNode, path: Vec<Pauli>, max_coeff: &mut f64, best_path: &mut Option<Vec<Pauli>>) {
        if let Some(coeff) = node.value {
            let abs_coeff = coeff.re.abs();
            // Check if it's identity
            let is_identity = path.iter().all(|&p| p == Pauli::I);
            
            if !is_identity && abs_coeff > *max_coeff {
                *max_coeff = abs_coeff;
                *best_path = Some(path.clone());
            }
        }

        for pauli in [Pauli::I, Pauli::X, Pauli::Y, Pauli::Z] {
            if let Some(child) = node.get_child(pauli) {
                let mut new_path = path.clone();
                new_path.push(pauli);
                self.find_max_recursive(child, new_path, max_coeff, best_path);
            }
        }
    }

    /// Fast check if tree only contains identity (or is empty)
    pub fn is_identity_only(&self) -> bool {
        self.check_identity_only_recursive(&self.root, 0)
    }

    fn check_identity_only_recursive(&self, node: &TreeNode, level: usize) -> bool {
        if let Some(_) = node.value {
            // If this node has a value, check if the path level corresponds to non-identity branches elsewhere
            // Actually, we can just check if any child other than I has descendants with values.
        }

        for pauli in [Pauli::X, Pauli::Y, Pauli::Z] {
            if node.get_child(pauli).is_some() {
                return false;
            }
        }

        if let Some(i_child) = node.get_child(Pauli::I) {
            return self.check_identity_only_recursive(i_child, level + 1);
        }

        true
    }

    /// Parallel collection of all Pauli strings
    pub fn to_pauli_strings_parallel(&self) -> Vec<PauliString> {
        // Collect using parallel iteration over the first few levels of the tree
        // This is a simplified parallelization
        let mut result = Vec::new();
        let first_level_children: Vec<_> = [Pauli::I, Pauli::X, Pauli::Y, Pauli::Z]
            .iter()
            .filter_map(|&p| self.root.get_child(p).map(|c| (p, c)))
            .collect();

        let partials: Vec<Vec<PauliString>> = first_level_children
            .into_par_iter()
            .map(|(p, child)| {
                let mut local_res = Vec::new();
                self.collect_recursive(child, vec![p], &mut local_res);
                local_res
            })
            .collect();
        
        // Include root value if exists
        if let Some(val) = self.root.value {
            result.push(PauliString::new(vec![Pauli::I; self.depth], val));
        }

        for p in partials {
            result.extend(p);
        }
        result
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_basic_operations() {
        let mut tree = PauliTree::new(3);
        let paulis = vec![Pauli::X, Pauli::Y, Pauli::Z];
        tree.insert(&paulis, Complex64::new(1.5, 0.0));

        assert!(tree.exists(&paulis));
        assert_eq!(tree.get_value(&paulis), Some(Complex64::new(1.5, 0.0)));
    }
}
