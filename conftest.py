"""
Pytest configuration and fixtures for HR Connect Pro+ tests.
Updated for Streamlit application testing.
"""
import os
import pytest
from unittest.mock import Mock, patch
import sys

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

@pytest.fixture(scope="session")
def mock_supabase_client():
    """Create a mock Supabase client for testing."""
    mock_client = Mock()
    
    # Mock table method
    mock_table = Mock()
    mock_client.table.return_value = mock_table
    
    # Mock common query methods
    mock_select = Mock()
    mock_select.eq.return_value = mock_select
    mock_select.in_.return_value = mock_select
    mock_select.order.return_value = mock_select
    mock_select.gte.return_value = mock_select
    mock_select.lte.return_value = mock_select
    mock_select.single.return_value = mock_select
    mock_select.limit.return_value = mock_select
    mock_select.execute.return_value = Mock(data=[])
    
    mock_table.select.return_value = mock_select
    mock_table.insert.return_value = Mock()
    mock_table.update.return_value = mock_select
    mock_table.delete.return_value = mock_select
    
    return mock_client

@pytest.fixture(scope="function")
def mock_streamlit_session():
    """Create a mock Streamlit session state."""
    return {
        'authenticated': False,
        'user': None,
        'current_page': 'Dashboard'
    }

@pytest.fixture(scope="function")
def mock_user():
    """Create a mock user for testing."""
    return {
        'id': 'test-user-id',
        'email': 'test@example.com',
        'name': 'Test User',
        'role': 'employee',
        'department': 'Engineering'
    }

@pytest.fixture(scope="function")
def mock_admin_user():
    """Create a mock admin user for testing."""
    return {
        'id': 'test-admin-id',
        'email': 'admin@example.com',
        'name': 'Admin User',
        'role': 'admin',
        'department': 'Administration'
    }

@pytest.fixture(scope="function")
def env_vars(monkeypatch):
    """Set up environment variables for testing."""
    monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "test-key")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret-key")
    monkeypatch.setenv("ADMIN_EMAIL", "admin@hrconnect.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "Admin@123")

# Pytest configuration
def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
