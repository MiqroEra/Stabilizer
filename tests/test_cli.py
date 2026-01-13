"""
Tests for CLI functionality.
"""
import os
import sys
import json
import pytest
import tempfile
import subprocess
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class TestCLI:
    """Test command-line interface."""
    
    @pytest.fixture
    def test_hamiltonian(self):
        """Create a temporary test Hamiltonian file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("-1.0*ZI\n")
            f.write("-0.5*IZ\n")
            f.write("0.1*II\n")
            temp_file = f.name
        
        yield temp_file
        
        # Cleanup
        if os.path.exists(temp_file):
            os.unlink(temp_file)
    
    def test_run_command(self, test_hamiltonian):
        """Test basic run command."""
        result = subprocess.run(
            [sys.executable, '-m', 'stabilizer.cli', 'run', test_hamiltonian],
            capture_output=True,
            text=True
        )
        
        assert result.returncode == 0
        assert 'CALCULATION COMPLETED' in result.stdout
        assert '-1.4000000000' in result.stdout
    
    def test_run_with_json_output(self, test_hamiltonian):
        """Test run command with JSON output."""
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            output_file = f.name
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'stabilizer.cli', 'run', 
                 test_hamiltonian, '--output', output_file],
                capture_output=True,
                text=True
            )
            
            assert result.returncode == 0
            assert os.path.exists(output_file)
            
            # Check JSON content
            with open(output_file, 'r') as f:
                data = json.load(f)
            
            assert 'energy' in data
            assert 'states' in data
            assert 'num_qubits' in data
            assert abs(data['energy'] - (-1.4)) < 1e-10
            
        finally:
            if os.path.exists(output_file):
                os.unlink(output_file)
    
    def test_run_with_timing(self, test_hamiltonian):
        """Test run command with timing."""
        result = subprocess.run(
            [sys.executable, '-m', 'stabilizer.cli', 'run', 
             test_hamiltonian, '--timing'],
            capture_output=True,
            text=True
        )
        
        assert result.returncode == 0
        assert 'Calculation time:' in result.stdout
        assert 'ms' in result.stdout
    
    def test_analyze_command(self, test_hamiltonian):
        """Test analyze command."""
        result = subprocess.run(
            [sys.executable, '-m', 'stabilizer.cli', 'analyze', test_hamiltonian],
            capture_output=True,
            text=True
        )
        
        assert result.returncode == 0
        assert 'ANALYSIS RESULTS' in result.stdout
        assert 'Qubits: 2' in result.stdout
    
    def test_analyze_verbose(self, test_hamiltonian):
        """Test analyze command with verbose flag."""
        result = subprocess.run(
            [sys.executable, '-m', 'stabilizer.cli', 'analyze', 
             test_hamiltonian, '--verbose'],
            capture_output=True,
            text=True
        )
        
        assert result.returncode == 0
        assert 'Qubit states:' in result.stdout
        assert 'Qubit 0:' in result.stdout
    
    def test_invalid_file(self):
        """Test with non-existent file."""
        result = subprocess.run(
            [sys.executable, '-m', 'stabilizer.cli', 'run', 'nonexistent.txt'],
            capture_output=True,
            text=True
        )
        
        assert result.returncode == 1
        assert 'not found' in result.stderr
    
    def test_help_command(self):
        """Test help output."""
        result = subprocess.run(
            [sys.executable, '-m', 'stabilizer.cli', '--help'],
            capture_output=True,
            text=True
        )
        
        assert result.returncode == 0
        assert 'Hartree-Fock Stabilizer' in result.stdout
        assert 'run' in result.stdout
        assert 'analyze' in result.stdout


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
