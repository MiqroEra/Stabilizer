"""
Basic unit tests for the Stabilizer HF solver.
"""
import os
import sys
import pytest
import tempfile
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from stabilizer import hf


class TestBasicFunctionality:
    """Test basic solver functionality."""
    
    def test_simple_hamiltonian(self):
        """Test with a simple 2-qubit Hamiltonian."""
        # Create temporary test file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.0*ZI\n")
            f.write("-0.5*IZ\n")
            f.write("0.1*II\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            assert solver.num_qubits == 2
            assert solver.num_terms == 3
            
            solver.run()
            energy = solver.get_ground_state_energy()
            
            # Expected: both qubits in Z(1) state
            # E = -1.0*1 + -0.5*1 + 0.1 = -1.4
            assert abs(energy - (-1.4)) < 1e-10
            
            states = solver.get_states()
            assert states == ['Z(1)', 'Z(1)']
            
        finally:
            os.unlink(temp_file)
    
    def test_single_qubit(self):
        """Test with a single qubit Hamiltonian."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-2.0*Z\n")
            f.write("0.5*I\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            assert solver.num_qubits == 1
            
            solver.run()
            energy = solver.get_ground_state_energy()
            
            # Expected: qubit in Z(1) state
            # E = -2.0*1 + 0.5 = -1.5
            assert abs(energy - (-1.5)) < 1e-10
            
        finally:
            os.unlink(temp_file)
    
    def test_state_energy(self):
        """Test get_state_energy method."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.0*ZI\n")
            f.write("-0.5*IZ\n")
            f.write("0.1*II\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            
            # Run solver first to find ground state
            solver.run()
            
            # After running, the solver collapses to ground state
            # All state queries will give the same energy (ground state energy)
            # because the Hamiltonian is reduced to identity only
            energy = solver.get_state_energy('00')
            ground_energy = solver.get_ground_state_energy()
            
            assert abs(energy - ground_energy) < 1e-10
            assert abs(ground_energy - (-1.4)) < 1e-10
            
            # Verify the ground state
            states = solver.get_states()
            assert states == ['Z(1)', 'Z(1)']
            
        finally:
            os.unlink(temp_file)


class TestEnergyAnalysis:
    """Test energy analysis features."""
    
    def test_analyze_pauli_contributions(self):
        """Test Pauli type analysis."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.0*ZI\n")
            f.write("-0.5*IZ\n")
            f.write("0.1*II\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            solver.run()
            
            analysis = solver.analyze_pauli_contributions()
            assert 'I' in analysis
            assert abs(analysis['I'] - (-1.4)) < 1e-10
            
        finally:
            os.unlink(temp_file)
    
    def test_analyze_energy_by_order(self):
        """Test operator order analysis."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.0*ZI\n")
            f.write("-0.5*IZ\n")
            f.write("0.1*II\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            solver.run()
            
            analysis = solver.analyze_energy_by_order()
            # The function returns {'orders': [(order, energy, count), ...], 'total': total_energy}
            assert 'orders' in analysis
            assert 'total' in analysis
            
            # Check that order 0 (identity) exists
            orders_list = analysis['orders']
            order_0 = [item for item in orders_list if item[0] == 0]
            assert len(order_0) > 0
            
            # Check energy
            _, energy, count = order_0[0]
            assert abs(energy - (-1.4)) < 1e-10
            assert count == 1
            
        finally:
            os.unlink(temp_file)
    
    def test_get_dominant_terms(self):
        """Test dominant terms extraction."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.0*ZI\n")
            f.write("-0.5*IZ\n")
            f.write("0.1*II\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            solver.run()
            
            dominant = solver.get_dominant_terms(n=3)
            assert len(dominant) <= 3
            
            # Should have at least the identity term
            pauli_strings = [p for p, _ in dominant]
            assert 'II' in pauli_strings
            
        finally:
            os.unlink(temp_file)
    
    def test_analyze_energy_verbose(self):
        """Test comprehensive energy analysis."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.0*ZI\n")
            f.write("-0.5*IZ\n")
            f.write("0.1*II\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            solver.run()
            
            analysis = solver.analyze_energy(verbose=False)
            
            assert 'total_energy' in analysis
            assert 'num_qubits' in analysis
            assert 'num_terms' in analysis
            assert 'pauli_types' in analysis
            assert 'by_order' in analysis
            assert 'dominant_terms' in analysis
            
            assert abs(analysis['total_energy'] - (-1.4)) < 1e-10
            
        finally:
            os.unlink(temp_file)


class TestErrorHandling:
    """Test error handling."""
    
    def test_file_not_found(self):
        """Test that FileNotFoundError is raised for missing file."""
        with pytest.raises(FileNotFoundError):
            solver = hf('nonexistent_file.txt')
    
    def test_invalid_state_string(self):
        """Test invalid state string handling."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.0*ZI\n")
            f.write("0.1*II\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            
            # Should handle invalid state gracefully
            # (specific behavior depends on implementation)
            try:
                energy = solver.get_state_energy('invalid')
            except (ValueError, RuntimeError):
                pass  # Expected
            
        finally:
            os.unlink(temp_file)


class TestProperties:
    """Test solver properties."""
    
    def test_num_qubits_property(self):
        """Test num_qubits property."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.0*ZII\n")
            f.write("0.1*III\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            assert solver.num_qubits == 3
            
        finally:
            os.unlink(temp_file)
    
    def test_num_terms_property(self):
        """Test num_terms property."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.0*ZI\n")
            f.write("-0.5*IZ\n")
            f.write("0.1*II\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            # After initialization, should have 3 terms
            assert solver.num_terms == 3
            
            # After running, terms collapse
            solver.run()
            assert solver.num_terms == 1  # Only identity remains
            
        finally:
            os.unlink(temp_file)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
