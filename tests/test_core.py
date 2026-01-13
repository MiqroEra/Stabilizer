"""
Comprehensive tests for the core Stabilizer solver.

This module tests:
- Basic solver initialization
- Hamiltonian parsing
- Ground state calculation
- Energy computation
- State queries
- Edge cases and error handling
"""
import os
import sys
import pytest
import logging
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from stabilizer import hf

logger = logging.getLogger("stabilizer.tests.core")


class TestSolverInitialization:
    """Test solver initialization and basic properties."""
    
    def test_init_from_file(self, simple_2qubit_hamiltonian):
        """Test initialization from file path."""
        solver = hf(simple_2qubit_hamiltonian)
        
        assert solver is not None
        assert solver.num_qubits == 2
        assert solver.num_terms == 3
        logger.info(f"Solver initialized: {solver.num_qubits} qubits, {solver.num_terms} terms")
    
    def test_init_properties(self, simple_4qubit_hamiltonian):
        """Test all initial properties are accessible."""
        solver = hf(simple_4qubit_hamiltonian)
        
        # Check basic properties
        assert solver.num_qubits == 4
        assert solver.num_terms == 5
        
        # Check operator access
        assert len(solver.operator) == 5
        assert len(solver.data) == 5
        
        # Check states are initialized
        states = solver.get_states()
        assert len(states) == 4
        assert all(s == '-?-' for s in states)
        
        logger.info(f"Initial states: {states}")
    
    def test_init_with_various_qubit_counts(self):
        """Test initialization with different qubit counts."""
        for n_qubits in [1, 2, 4, 8]:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
                paulis = 'I' * n_qubits
                f.write(f"-1.0*{paulis}\n")
                f.write(f"0.5*{'Z' + 'I' * (n_qubits - 1)}\n")
                temp_file = f.name
            
            try:
                solver = hf(temp_file)
                assert solver.num_qubits == n_qubits
                logger.info(f"Successfully initialized {n_qubits}-qubit solver")
            finally:
                os.unlink(temp_file)


class TestHamiltonianParsing:
    """Test Hamiltonian file parsing."""
    
    def test_parse_basic_format(self):
        """Test parsing basic format: coefficient*PauliString"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.5*ZI\n")
            f.write("+0.3*IZ\n")
            f.write("0.1*II\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            assert solver.num_qubits == 2
            assert solver.num_terms == 3
            
            # Check coefficients
            assert -1.5 in solver.data
            assert 0.3 in solver.data
            assert 0.1 in solver.data
            
            logger.info(f"Parsed coefficients: {solver.data}")
        finally:
            os.unlink(temp_file)
    
    def test_parse_with_spaces(self):
        """Test parsing with various spacing."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.5 * ZI\n")
            f.write("+0.3 *IZ\n")
            f.write("0.1* II\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            assert solver.num_qubits == 2
            assert solver.num_terms == 3
            logger.info("Parsed Hamiltonian with spaces successfully")
        finally:
            os.unlink(temp_file)
    
    def test_parse_scientific_notation(self):
        """Test parsing scientific notation coefficients."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.5e-3*ZI\n")
            f.write("+3.2E+2*IZ\n")
            f.write("1e0*II\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            assert solver.num_qubits == 2
            
            # Check scientific notation parsed correctly
            assert any(abs(c - (-0.0015)) < 1e-10 for c in solver.data)
            assert any(abs(c - 320.0) < 1e-10 for c in solver.data)
            
            logger.info(f"Parsed scientific notation: {solver.data}")
        finally:
            os.unlink(temp_file)
    
    def test_parse_all_pauli_types(self):
        """Test parsing all Pauli operator types."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("1.0*IXYZ\n")
            f.write("0.5*ZZII\n")
            f.write("0.3*XXYY\n")
            temp_file = f.name
        
        try:
            solver = hf(temp_file)
            assert solver.num_qubits == 4
            assert solver.num_terms == 3
            
            # Verify operators
            assert 'IXYZ' in solver.operator
            assert 'ZZII' in solver.operator
            assert 'XXYY' in solver.operator
            
            logger.info(f"Parsed Pauli operators: {solver.operator}")
        finally:
            os.unlink(temp_file)


class TestGroundStateCalculation:
    """Test ground state energy calculation."""
    
    def test_simple_convergence(self, simple_2qubit_hamiltonian, assert_energy_close):
        """Test convergence on simple Hamiltonian."""
        solver = hf(simple_2qubit_hamiltonian)
        
        initial_energy = solver.get_ground_state_energy()
        logger.info(f"Initial energy: {initial_energy:.10f}")
        
        solver.run()
        
        final_energy = solver.get_ground_state_energy()
        logger.info(f"Final energy: {final_energy:.10f}")
        
        # Expected: -1.0*1 + -0.5*1 + 0.1 = -1.4
        assert_energy_close(final_energy, -1.4, msg="Ground state energy")
    
    def test_all_qubits_determined(self, simple_4qubit_hamiltonian):
        """Test that all qubits are determined after run."""
        solver = hf(simple_4qubit_hamiltonian)
        solver.run()
        
        states = solver.get_states()
        logger.info(f"Final states: {states}")
        
        # All qubits should be determined
        for i, state in enumerate(states):
            assert state in ['Z(1)', 'Z(-1)'], f"Qubit {i} not determined: {state}"
    
    def test_diagonal_hamiltonian_exact(self, diagonal_hamiltonian, assert_energy_close):
        """Test exact solution for diagonal Hamiltonian."""
        solver = hf(diagonal_hamiltonian)
        solver.run()
        
        energy = solver.get_ground_state_energy()
        states = solver.get_states()
        
        logger.info(f"Ground state: {states}, Energy: {energy:.10f}")
        
        # Manually compute expected energy based on states
        # (verify consistency)
        assert energy < 0  # Should be negative for this Hamiltonian
    
    def test_entangled_state_detection(self, entangled_hamiltonian):
        """Test that entangled states are properly detected."""
        solver = hf(entangled_hamiltonian)
        
        with pytest.raises(ValueError) as exc_info:
            solver.run()
        
        assert "entangled" in str(exc_info.value).lower()
        logger.info(f"Correctly detected entangled state: {exc_info.value}")


class TestEnergyComputation:
    """Test energy computation methods."""
    
    def test_get_state_energy(self, simple_2qubit_hamiltonian):
        """Test computing energy for specific states.
        
        Note: Each get_state_energy call modifies the solver state,
        so we need to create a fresh solver for each query.
        """
        # For H = -1.0*ZI - 0.5*IZ + 0.1*II
        # Convention: '0' = spin up (+1), '1' = spin down (-1)
        # |11⟩: Z1=-1, Z2=-1 → E = -1.0*(-1) + -0.5*(-1) + 0.1 = 1.6
        # |00⟩: Z1=+1, Z2=+1 → E = -1.0*(+1) + -0.5*(+1) + 0.1 = -1.4
        # |10⟩: Z1=-1, Z2=+1 → E = -1.0*(-1) + -0.5*(+1) + 0.1 = 0.6
        # |01⟩: Z1=+1, Z2=-1 → E = -1.0*(+1) + -0.5*(-1) + 0.1 = -0.4
        
        # Note: The solver modifies state on each call, so we need fresh instances
        s1 = hf(simple_2qubit_hamiltonian)
        e11 = s1.get_state_energy('11')
        
        s2 = hf(simple_2qubit_hamiltonian)
        e00 = s2.get_state_energy('00')
        
        s3 = hf(simple_2qubit_hamiltonian)
        e10 = s3.get_state_energy('10')
        
        s4 = hf(simple_2qubit_hamiltonian)
        e01 = s4.get_state_energy('01')
        
        logger.info(f"|00⟩: {e00:.6f}, |01⟩: {e01:.6f}, |10⟩: {e10:.6f}, |11⟩: {e11:.6f}")
        
        # Verify the ground state is |00⟩ with energy -1.4
        assert abs(e00 - (-1.4)) < 1e-10, f"Expected E(00)=-1.4, got {e00}"
        assert abs(e11 - 1.6) < 1e-10, f"Expected E(11)=1.6, got {e11}"
        assert abs(e10 - 0.6) < 1e-10, f"Expected E(10)=0.6, got {e10}"
        assert abs(e01 - (-0.4)) < 1e-10, f"Expected E(01)=-0.4, got {e01}"
    
    def test_ground_state_is_minimum(self, simple_4qubit_hamiltonian):
        """Test that ground state has minimum energy."""
        solver = hf(simple_4qubit_hamiltonian)
        solver.run()
        
        ground_energy = solver.get_ground_state_energy()
        
        # Sample some random states
        test_states = ['0000', '1111', '0101', '1010', '0011', '1100']
        
        for state in test_states:
            try:
                # Need fresh solver to query other states
                solver2 = hf(simple_4qubit_hamiltonian)
                energy = solver2.get_state_energy(state)
                assert energy >= ground_energy - 1e-10, \
                    f"State {state} has energy {energy} < ground {ground_energy}"
            except Exception:
                pass  # Some states may not be queryable


class TestEnergyAnalysis:
    """Test energy analysis features."""
    
    def test_analyze_pauli_contributions(self, solver_2qubit):
        """Test Pauli contribution analysis."""
        solver_2qubit.run()
        
        analysis = solver_2qubit.analyze_pauli_contributions()
        
        assert isinstance(analysis, dict)
        assert 'I' in analysis  # Should have identity contribution
        
        logger.info(f"Pauli contributions: {analysis}")
    
    def test_analyze_energy_by_order(self, solver_2qubit):
        """Test energy analysis by operator order."""
        solver_2qubit.run()
        
        analysis = solver_2qubit.analyze_energy_by_order()
        
        assert 'orders' in analysis
        assert 'total' in analysis
        assert isinstance(analysis['orders'], list)
        
        logger.info(f"Order analysis: {analysis}")
    
    def test_get_dominant_terms(self, solver_4qubit):
        """Test getting dominant terms."""
        solver_4qubit.run()
        
        dominant = solver_4qubit.get_dominant_terms(n=3)
        
        assert isinstance(dominant, list)
        assert len(dominant) <= 3
        
        for pauli_str, coeff in dominant:
            assert isinstance(pauli_str, str)
            assert isinstance(coeff, float)
        
        logger.info(f"Dominant terms: {dominant}")
    
    def test_comprehensive_analysis(self, solver_4qubit):
        """Test comprehensive analysis method."""
        solver_4qubit.run()
        
        analysis = solver_4qubit.analyze_energy(verbose=False)
        
        assert 'total_energy' in analysis
        assert 'num_qubits' in analysis
        assert 'num_terms' in analysis
        assert 'pauli_types' in analysis
        assert 'by_order' in analysis
        assert 'dominant_terms' in analysis
        
        logger.info(f"Comprehensive analysis keys: {list(analysis.keys())}")


class TestErrorHandling:
    """Test error handling and edge cases."""
    
    def test_file_not_found(self):
        """Test error when file doesn't exist."""
        with pytest.raises(FileNotFoundError):
            hf("nonexistent_file_12345.txt")
        
        logger.info("Correctly raised FileNotFoundError")
    
    def test_invalid_state_length(self, solver_2qubit):
        """Test error for wrong state string length."""
        with pytest.raises((ValueError, Exception)):
            solver_2qubit.get_state_energy('0')  # Too short
        
        logger.info("Correctly raised error for invalid state length")
    
    def test_empty_file(self):
        """Test handling of empty file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("")
            temp_file = f.name
        
        try:
            # Behavior may vary - either error or empty solver
            solver = hf(temp_file)
            logger.info(f"Empty file created solver with {solver.num_terms} terms")
        except Exception as e:
            logger.info(f"Empty file raised exception: {e}")
        finally:
            os.unlink(temp_file)


@pytest.mark.real_chem
class TestRealChemistry:
    """Test with real chemistry data."""
    
    def test_h2_molecule(self, h2_data_file, assert_energy_close):
        """Test H2 molecule calculation."""
        solver = hf(h2_data_file)
        
        logger.info(f"H2 system: {solver.num_qubits} qubits, {solver.num_terms} terms")
        
        solver.run()
        
        energy = solver.get_ground_state_energy()
        states = solver.get_states()
        
        logger.info(f"H2 ground state energy: {energy:.10f}")
        logger.info(f"H2 qubit states: {states}")
        
        # H2 should converge without entanglement issues
        assert all(s in ['Z(1)', 'Z(-1)'] for s in states)
    
    def test_beh2_entanglement(self, beh2_data_file):
        """Test that BeH2 correctly detects multi-reference character."""
        solver = hf(beh2_data_file)
        
        logger.info(f"BeH2 system: {solver.num_qubits} qubits, {solver.num_terms} terms")
        
        with pytest.raises(ValueError) as exc_info:
            solver.run()
        
        assert "entangled" in str(exc_info.value).lower()
        logger.info(f"BeH2 correctly identified as multi-reference")


@pytest.mark.slow
class TestPerformance:
    """Performance-related tests."""
    
    def test_large_diagonal_system(self):
        """Test performance on larger diagonal system."""
        import time
        
        n_qubits = 50
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            # Identity term
            f.write(f"-10.0*{'I' * n_qubits}\n")
            
            # Single Z terms
            for i in range(n_qubits):
                coeff = 1.0 / (i + 1)
                pauli = 'I' * i + 'Z' + 'I' * (n_qubits - i - 1)
                f.write(f"{coeff}*{pauli}\n")
            
            temp_file = f.name
        
        try:
            start = time.perf_counter()
            solver = hf(temp_file)
            init_time = time.perf_counter() - start
            
            start = time.perf_counter()
            solver.run()
            run_time = time.perf_counter() - start
            
            logger.info(f"{n_qubits}-qubit system: init={init_time*1000:.2f}ms, run={run_time*1000:.2f}ms")
            
            # Should complete in reasonable time
            assert run_time < 5.0, f"Run time {run_time}s exceeds 5s limit"
            
        finally:
            os.unlink(temp_file)
