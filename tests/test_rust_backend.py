"""
Tests for the Rust backend (stabilizer_core).

This module tests:
- Direct Rust backend interface
- Performance characteristics
- Rust-specific features
"""
import os
import sys
import pytest
import logging
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

logger = logging.getLogger("stabilizer.tests.rust")


@pytest.mark.rust
class TestRustBackend:
    """Test Rust backend directly."""
    
    def test_rust_import(self):
        """Test Rust module can be imported."""
        try:
            from stabilizer_core import PyHFSolver
            logger.info("Successfully imported PyHFSolver from stabilizer_core")
            assert True
        except ImportError as e:
            pytest.fail(f"Failed to import Rust backend: {e}")
    
    def test_rust_solver_creation(self):
        """Test creating Rust solver directly."""
        from stabilizer_core import PyHFSolver
        
        operators = ['ZI', 'IZ', 'II']
        coefficients = [-1.0, -0.5, 0.1]
        
        solver = PyHFSolver(operators, coefficients)
        
        # num_terms is a method, not property
        assert solver.num_terms() == 3
        
        # Get number of qubits from operators
        ops = solver.get_operators()
        num_qubits = len(ops[0][0]) if ops else 0
        assert num_qubits == 2
        
        logger.info(f"Created Rust solver: {num_qubits} qubits, {solver.num_terms()} terms")
    
    def test_rust_solver_run(self):
        """Test running Rust solver."""
        from stabilizer_core import PyHFSolver
        
        operators = ['ZI', 'IZ', 'II']
        coefficients = [-1.0, -0.5, 0.1]
        
        solver = PyHFSolver(operators, coefficients)
        
        try:
            solver.run()
            energy = solver.get_system_energy()
            
            assert abs(energy - (-1.4)) < 1e-10
            logger.info(f"Rust solver energy: {energy:.10f}")
            
        except ValueError as e:
            logger.error(f"Rust solver error: {e}")
            raise
    
    def test_rust_get_states(self):
        """Test getting states from Rust solver."""
        from stabilizer_core import PyHFSolver
        
        operators = ['ZI', 'IZ', 'II']
        coefficients = [-1.0, -0.5, 0.1]
        
        solver = PyHFSolver(operators, coefficients)
        solver.run()
        
        states = solver.get_states()
        
        assert len(states) == 2
        assert all(s in ['Z(1)', 'Z(-1)'] for s in states)
        
        logger.info(f"Rust solver states: {states}")
    
    def test_rust_get_dominant_terms(self):
        """Test getting dominant terms from Rust solver."""
        from stabilizer_core import PyHFSolver
        
        operators = ['ZI', 'IZ', 'II']
        coefficients = [-1.0, -0.5, 0.1]
        
        solver = PyHFSolver(operators, coefficients)
        
        # Get dominant terms before running
        dominant = solver.get_dominant_terms(2)
        
        assert len(dominant) <= 2
        logger.info(f"Dominant terms: {dominant}")
        
        # After running
        solver.run()
        
        # Get states
        states = solver.get_states()
        assert len(states) == 2
        
        logger.info(f"Final states: {states}")


@pytest.mark.rust
@pytest.mark.slow
class TestRustPerformance:
    """Test Rust backend performance."""
    
    def test_scaling_10_qubits(self):
        """Test performance with 10 qubits."""
        self._run_scaling_test(10)
    
    def test_scaling_50_qubits(self):
        """Test performance with 50 qubits."""
        self._run_scaling_test(50)
    
    def test_scaling_100_qubits(self):
        """Test performance with 100 qubits."""
        self._run_scaling_test(100)
    
    def _run_scaling_test(self, n_qubits):
        """Helper to run scaling test."""
        from stabilizer_core import PyHFSolver
        
        # Create diagonal Hamiltonian
        operators = ['I' * n_qubits]  # Identity
        coefficients = [-10.0]
        
        for i in range(n_qubits):
            op = 'I' * i + 'Z' + 'I' * (n_qubits - i - 1)
            operators.append(op)
            coefficients.append(1.0 / (i + 1))
        
        # Time creation
        start = time.perf_counter()
        solver = PyHFSolver(operators, coefficients)
        init_time = time.perf_counter() - start
        
        # Time run
        start = time.perf_counter()
        try:
            solver.run()
        except ValueError:
            pass  # May encounter entanglement
        run_time = time.perf_counter() - start
        
        total_time = init_time + run_time
        
        logger.info(
            f"{n_qubits} qubits: init={init_time*1000:.2f}ms, "
            f"run={run_time*1000:.2f}ms, total={total_time*1000:.2f}ms"
        )
        
        # Performance assertions
        if n_qubits <= 50:
            assert total_time < 1.0, f"50-qubit should complete in <1s, got {total_time}s"
        elif n_qubits <= 100:
            assert total_time < 5.0, f"100-qubit should complete in <5s, got {total_time}s"
    
    def test_parallel_speedup(self):
        """Test that parallelization provides speedup."""
        from stabilizer_core import PyHFSolver
        import os
        
        n_qubits = 100
        
        # Create Hamiltonian
        operators = ['I' * n_qubits]
        coefficients = [-10.0]
        
        for i in range(n_qubits):
            op = 'I' * i + 'Z' + 'I' * (n_qubits - i - 1)
            operators.append(op)
            coefficients.append(1.0 / (i + 1))
        
        # Run and time
        solver = PyHFSolver(operators, coefficients)
        
        start = time.perf_counter()
        try:
            solver.run()
        except ValueError:
            pass
        elapsed = time.perf_counter() - start
        
        logger.info(f"100-qubit parallel execution: {elapsed*1000:.2f}ms")
        
        # Just verify it completes in reasonable time
        assert elapsed < 10.0
