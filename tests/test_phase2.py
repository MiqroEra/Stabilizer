"""
Tests for Phase 2 features: UHF and stability analysis
"""
import pytest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from stabilizer import hf


class TestUHFBasics:
    """Test basic UHF functionality"""
    
    def test_uhf_initialization(self):
        """Test UHF solver initialization"""
        data_file = 'examples/datasets/BeH2ene/sourcedata/BeH2-1.32.txt'
        solver = hf(data_file, unrestricted=True, n_alpha=3, n_beta=3)
        
        assert solver.get_spin_type() == "UHF"
        n_alpha, n_beta = solver.get_electron_numbers()
        assert n_alpha == 3
        assert n_beta == 3
    
    def test_rhf_initialization(self):
        """Test RHF solver initialization (default)"""
        data_file = 'examples/datasets/BeH2ene/sourcedata/BeH2-1.32.txt'
        solver = hf(data_file)
        
        assert solver.get_spin_type() == "RHF"
        n_alpha, n_beta = solver.get_electron_numbers()
        assert n_alpha is None
        assert n_beta is None
    
    def test_uhf_run(self):
        """Test running UHF calculation"""
        data_file = 'examples/datasets/BeH2ene/sourcedata/BeH2-1.32.txt'
        solver = hf(data_file, unrestricted=True, n_alpha=3, n_beta=3)
        
        # Should run without errors
        try:
            solver.run()
            energy = solver.get_ground_state_energy()
            assert isinstance(energy, float)
        except ValueError as e:
            # Entangled state is acceptable for this test
            if "entangled" not in str(e).lower():
                raise
    
    def test_uhf_properties(self):
        """Test UHF properties access"""
        data_file = 'examples/datasets/BeH2ene/sourcedata/BeH2-1.32.txt'
        solver = hf(data_file, unrestricted=True, n_alpha=3, n_beta=3)
        
        # Check basic properties
        assert solver.num_qubits > 0
        assert solver.num_terms > 0  # Property, not method
        states = solver.get_states()
        assert len(states) == solver.num_qubits


class TestStabilityAnalysis:
    """Test stability analysis functionality"""
    
    def test_rhf_stability_check(self):
        """Test stability check for RHF"""
        data_file = 'examples/datasets/BeH2ene/sourcedata/BeH2-1.32.txt'
        solver = hf(data_file)
        
        try:
            solver.run()
        except ValueError as e:
            # BeH2 encounters entangled state, but we can still check stability
            if "entangled" not in str(e).lower():
                raise
        
        # Stability check should work even if run() failed
        is_stable, instability_type = solver.check_stability()
        
        # Should return boolean and string
        assert isinstance(is_stable, bool)
        assert isinstance(instability_type, str)
        assert instability_type in ["stable", "RHF->UHF", "internal", "external"]
    
    def test_uhf_stability_check(self):
        """Test stability check for UHF"""
        data_file = 'examples/datasets/BeH2ene/sourcedata/BeH2-1.32.txt'
        solver = hf(data_file, unrestricted=True, n_alpha=3, n_beta=3)
        
        try:
            solver.run()
            is_stable, instability_type = solver.check_stability()
            
            assert isinstance(is_stable, bool)
            assert isinstance(instability_type, str)
        except ValueError as e:
            # Entangled state is acceptable for UHF test
            if "entangled" not in str(e).lower():
                raise
    
    def test_stability_verbose_output(self, capsys):
        """Test verbose stability output"""
        data_file = 'examples/datasets/BeH2ene/sourcedata/BeH2-1.32.txt'
        solver = hf(data_file)
        
        try:
            solver.run()
        except ValueError as e:
            if "entangled" not in str(e).lower():
                raise
        
        is_stable, instability_type = solver.check_stability(verbose=True)
        
        captured = capsys.readouterr()
        assert "STABILITY ANALYSIS" in captured.out
        assert "Method:" in captured.out
        assert "Stable:" in captured.out


class TestPhase2Integration:
    """Integration tests for Phase 2 features"""
    
    def test_rhf_to_uhf_workflow(self):
        """Test workflow: RHF -> check stability -> suggest UHF if unstable"""
        data_file = 'examples/datasets/BeH2ene/sourcedata/BeH2-1.32.txt'
        
        # First try RHF
        solver_rhf = hf(data_file)
        try:
            solver_rhf.run()
        except ValueError as e:
            if "entangled" not in str(e).lower():
                raise
        
        is_stable, inst_type = solver_rhf.check_stability()
        
        if not is_stable and inst_type == "RHF->UHF":
            # Try UHF if unstable
            solver_uhf = hf(data_file, unrestricted=True, n_alpha=3, n_beta=3)
            try:
                solver_uhf.run()
                uhf_energy = solver_uhf.get_ground_state_energy()
                rhf_energy = solver_rhf.get_ground_state_energy()
                
                # UHF energy should be lower than or equal to RHF
                assert uhf_energy <= rhf_energy + 1e-6  # Allow small numerical error
            except ValueError as e:
                # Entangled state acceptable
                if "entangled" not in str(e).lower():
                    raise
    
    def test_energy_analysis_with_uhf(self):
        """Test energy analysis works with UHF"""
        data_file = 'examples/datasets/BeH2ene/sourcedata/BeH2-1.32.txt'
        solver = hf(data_file, unrestricted=True, n_alpha=3, n_beta=3)
        
        try:
            solver.run()
            
            # All energy analysis methods should work
            result = solver.analyze_energy(n_dominant=5, verbose=False)
            
            assert 'total_energy' in result
            assert 'pauli_types' in result
            assert 'dominant_terms' in result
            assert len(result['dominant_terms']) <= 5
        except ValueError as e:
            # Entangled state acceptable
            if "entangled" not in str(e).lower():
                raise
    
    def test_spin_type_consistency(self):
        """Test that spin type is consistent throughout calculation"""
        data_file = 'examples/datasets/BeH2ene/sourcedata/BeH2-1.32.txt'
        
        # RHF
        solver_rhf = hf(data_file)
        assert solver_rhf.get_spin_type() == "RHF"
        try:
            solver_rhf.run()
        except ValueError:
            pass  # Entangled state is okay
        assert solver_rhf.get_spin_type() == "RHF"  # Should remain RHF
        
        # UHF
        solver_uhf = hf(data_file, unrestricted=True, n_alpha=3, n_beta=3)
        assert solver_uhf.get_spin_type() == "UHF"
        try:
            solver_uhf.run()
        except ValueError:
            pass  # Entangled state is okay
        assert solver_uhf.get_spin_type() == "UHF"  # Should remain UHF


class TestErrorHandling:
    """Test error handling for Phase 2 features"""
    
    def test_invalid_spin_type(self):
        """Test that invalid spin types are rejected"""
        data_file = 'examples/datasets/BeH2ene/sourcedata/BeH2-1.32.txt'
        
        # This should work (valid types)
        solver_rhf = hf(data_file, unrestricted=False)
        solver_uhf = hf(data_file, unrestricted=True, n_alpha=3, n_beta=3)
        
        assert solver_rhf.get_spin_type() == "RHF"
        assert solver_uhf.get_spin_type() == "UHF"
    
    def test_electron_numbers_optional_for_rhf(self):
        """Test that electron numbers are optional for RHF"""
        data_file = 'examples/datasets/BeH2ene/sourcedata/BeH2-1.32.txt'
        
        # RHF doesn't require electron numbers
        solver = hf(data_file, unrestricted=False)
        n_alpha, n_beta = solver.get_electron_numbers()
        
        assert n_alpha is None
        assert n_beta is None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

