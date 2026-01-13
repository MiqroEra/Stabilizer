"""
Pytest configuration and shared fixtures.
"""
import os
import sys
import pytest
import tempfile
import logging
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Configure logging for tests
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)8s] %(name)s: %(message)s'
)
logger = logging.getLogger("stabilizer.tests")


# ============================================================================
# Path fixtures
# ============================================================================

@pytest.fixture(scope="session")
def project_root():
    """Return project root directory."""
    return Path(__file__).parent.parent


@pytest.fixture(scope="session")
def examples_dir(project_root):
    """Return examples directory."""
    return project_root / "examples"


@pytest.fixture(scope="session")
def datasets_dir(examples_dir):
    """Return datasets directory."""
    return examples_dir / "datasets"


@pytest.fixture(scope="session")
def beh2_data_file(datasets_dir):
    """Return BeH2 Hamiltonian file path."""
    path = datasets_dir / "BeH2ene" / "sourcedata" / "BeH2-1.32.txt"
    if not path.exists():
        pytest.skip(f"BeH2 data file not found: {path}")
    return str(path)


@pytest.fixture(scope="session")
def h2_data_file(datasets_dir):
    """Return H2 Hamiltonian file path."""
    path = datasets_dir / "H2_sto3g" / "H2-0.74.txt"
    if not path.exists():
        pytest.skip(f"H2 data file not found: {path}")
    return str(path)


@pytest.fixture(scope="session")
def simple_test_file(datasets_dir):
    """Return simple test Hamiltonian file path."""
    path = datasets_dir / "test_hamiltonian.txt"
    if not path.exists():
        pytest.skip(f"Test Hamiltonian file not found: {path}")
    return str(path)


# ============================================================================
# Hamiltonian fixtures
# ============================================================================

@pytest.fixture
def simple_2qubit_hamiltonian():
    """Create a simple 2-qubit Hamiltonian file."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("-1.0*ZI\n")
        f.write("-0.5*IZ\n")
        f.write("0.1*II\n")
        temp_file = f.name
    
    logger.info(f"Created 2-qubit test Hamiltonian: {temp_file}")
    yield temp_file
    
    if os.path.exists(temp_file):
        os.unlink(temp_file)
        logger.debug(f"Cleaned up: {temp_file}")


@pytest.fixture
def simple_4qubit_hamiltonian():
    """Create a 4-qubit Hamiltonian file."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("-2.0*IIII\n")
        f.write("0.8*ZIII\n")
        f.write("-0.5*IZII\n")
        f.write("0.3*IIZI\n")
        f.write("-0.2*IIIZ\n")
        temp_file = f.name
    
    logger.info(f"Created 4-qubit test Hamiltonian: {temp_file}")
    yield temp_file
    
    if os.path.exists(temp_file):
        os.unlink(temp_file)


@pytest.fixture
def diagonal_hamiltonian():
    """Create a diagonal (Z-only) Hamiltonian - always solvable."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("-3.0*IIII\n")
        f.write("1.2*ZIII\n")
        f.write("-0.8*IZII\n")
        f.write("0.6*IIZI\n")
        f.write("-0.4*IIIZ\n")
        f.write("0.2*ZZII\n")
        f.write("-0.1*IIZZ\n")
        temp_file = f.name
    
    logger.info(f"Created diagonal Hamiltonian: {temp_file}")
    yield temp_file
    
    if os.path.exists(temp_file):
        os.unlink(temp_file)


@pytest.fixture
def entangled_hamiltonian():
    """Create a Hamiltonian that will produce entangled states."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("-1.0*IIII\n")
        f.write("0.5*XXXX\n")
        f.write("0.5*YYYY\n")
        f.write("0.3*ZZZZ\n")
        temp_file = f.name
    
    logger.info(f"Created entangled Hamiltonian: {temp_file}")
    yield temp_file
    
    if os.path.exists(temp_file):
        os.unlink(temp_file)


# ============================================================================
# Solver fixtures
# ============================================================================

@pytest.fixture
def solver_2qubit(simple_2qubit_hamiltonian):
    """Create and return a 2-qubit solver."""
    from stabilizer import hf
    solver = hf(simple_2qubit_hamiltonian)
    logger.info(f"Created solver: {solver.num_qubits} qubits, {solver.num_terms} terms")
    return solver


@pytest.fixture
def solver_4qubit(simple_4qubit_hamiltonian):
    """Create and return a 4-qubit solver."""
    from stabilizer import hf
    solver = hf(simple_4qubit_hamiltonian)
    logger.info(f"Created solver: {solver.num_qubits} qubits, {solver.num_terms} terms")
    return solver


# ============================================================================
# Test utilities
# ============================================================================

@pytest.fixture
def assert_energy_close():
    """Return a function to assert energy values are close."""
    def _assert_close(actual, expected, tol=1e-8, msg=""):
        diff = abs(actual - expected)
        assert diff < tol, f"{msg}: |{actual} - {expected}| = {diff} >= {tol}"
        logger.debug(f"Energy check passed: {actual:.10f} ≈ {expected:.10f} (diff={diff:.2e})")
    return _assert_close


# ============================================================================
# Test hooks for logging
# ============================================================================

def pytest_runtest_setup(item):
    """Log test setup."""
    logger.info(f"{'='*60}")
    logger.info(f"STARTING: {item.name}")
    logger.info(f"{'='*60}")


def pytest_runtest_teardown(item, nextitem):
    """Log test teardown."""
    logger.info(f"FINISHED: {item.name}")
    logger.info("")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Log test results."""
    outcome = yield
    report = outcome.get_result()
    
    if report.when == "call":
        if report.passed:
            logger.info(f"✅ PASSED: {item.name}")
        elif report.failed:
            logger.error(f"❌ FAILED: {item.name}")
        elif report.skipped:
            logger.warning(f"⏭️  SKIPPED: {item.name}")
