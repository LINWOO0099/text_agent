#!/usr/bin/env python3
"""
Text Agent - Unit Tests
Run with: pytest test_agent.py -v
"""

import pytest
import datetime
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from text_agent import TextAgent
from server_agent import ServerAgent


class TestTextAgent:
    """Tests for the core TextAgent class."""
    
    @pytest.fixture
    def agent(self):
        """Create agent instance for testing."""
        return TextAgent()
    
    def test_time_command(self, agent):
        """Test time command returns current time."""
        result = agent.process_command("what time is it")
        assert result['success'] is True
        assert '⏰' in result['response']
        assert 'Current time' in result['response']
    
    def test_date_command(self, agent):
        """Test date command returns current date."""
        result = agent.process_command("what is the date")
        assert result['success'] is True
        assert '📅' in result['response']
        assert 'Date' in result['response']
    
    def test_day_command(self, agent):
        """Test day command returns day of week."""
        result = agent.process_command("what day is it")
        assert result['success'] is True
        assert '📆' in result['response']
        assert 'Day' in result['response']
    
    def test_hello_command(self, agent):
        """Test greeting commands."""
        for greeting in ['hello', 'hi', 'hey']:
            result = agent.process_command(greeting)
            assert result['success'] is True
            assert '👋' in result['response']
    
    def test_help_command(self, agent):
        """Test help command shows available commands."""
        result = agent.process_command("help")
        assert result['success'] is True
        assert '📋' in result['response']
        assert 'Available commands' in result['response']
    
    def test_exit_command(self, agent):
        """Test exit command stops the agent."""
        agent.running = True
        result = agent.process_command("exit")
        assert result['success'] is True
        assert agent.running is False
    
    def test_search_command(self, agent):
        """Test search command."""
        result = agent.process_command("search for python tutorials")
        assert result['success'] is True
        assert '🔍' in result['response']
        assert 'python tutorials' in result['response']
    
    def test_search_empty(self, agent):
        """Test search with no query."""
        result = agent.process_command("search")
        assert result['success'] is False
    
    def test_open_command(self, agent):
        """Test open website command."""
        result = agent.process_command("open google")
        assert result['success'] is True
        assert 'google.com' in result['response']
    
    def test_open_unknown_site(self, agent):
        """Test open unknown website."""
        result = agent.process_command("open unknownsite")
        assert result['success'] is False
    
    def test_status_command(self, agent):
        """Test status/health command."""
        result = agent.process_command("status")
        assert result['success'] is True
        assert '✅' in result['response']
    
    def test_unknown_command(self, agent):
        """Test unknown command handling."""
        result = agent.process_command("xyzabc123")
        assert result['success'] is False
        assert '❓' in result['response']
    
    def test_sanitize_command(self, agent):
        """Test command sanitization."""
        # Dangerous characters should be removed
        dangerous = "test; rm -rf / && echo"
        sanitized = agent.sanitize_command(dangerous)
        assert ';' not in sanitized
        assert '&' not in sanitized
    
    def test_empty_command(self, agent):
        """Test empty command handling."""
        result = agent.process_command("")
        assert result['success'] is False


class TestServerAgent:
    """Tests for the ServerAgent class."""
    
    @pytest.fixture
    def server_agent(self):
        """Create server agent instance."""
        return ServerAgent()
    
    def test_time_command(self, server_agent):
        """Test time command."""
        result = server_agent.process_command("time")
        assert result['success'] is True
        assert '⏰' in result['response']
    
    def test_hello_command(self, server_agent):
        """Test greeting."""
        result = server_agent.process_command("hello")
        assert result['success'] is True
    
    def test_sanitize_injection(self, server_agent):
        """Test SQL/command injection prevention."""
        injection_attempts = [
            "'; DROP TABLE users; --",
            "$(rm -rf /)",
            "`whoami`",
            "${PATH}",
        ]
        for attempt in injection_attempts:
            sanitized = server_agent.sanitize_command(attempt)
            assert '$' not in sanitized
            assert '`' not in sanitized


class TestAPIEndpoints:
    """Tests for Flask API endpoints."""
    
    @pytest.fixture
    def client(self):
        """Create test client for Flask app."""
        from server_agent import app
        app.config['TESTING'] = True
        app.config['RATELIMIT_ENABLED'] = False
        with app.test_client() as client:
            yield client
    
    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get('/health')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'ok'
        assert data['agent'] == 'ready'
    
    def test_command_post_endpoint(self, client):
        """Test POST command endpoint."""
        response = client.post('/api/command',
                               json={'command': 'what time is it'})
        assert response.status_code == 200
        data = response.get_json()
        assert 'response' in data
        assert 'timestamp' in data
    
    def test_command_get_endpoint(self, client):
        """Test GET command endpoint."""
        response = client.get('/api/command/hello')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
    
    def test_help_endpoint(self, client):
        """Test help endpoint."""
        response = client.get('/api/help')
        assert response.status_code == 200
        data = response.get_json()
        assert 'commands' in data
    
    def test_invalid_json(self, client):
        """Test invalid JSON handling."""
        response = client.post('/api/command',
                               data='not json',
                               content_type='application/json')
        assert response.status_code == 400
    
    def test_missing_command(self, client):
        """Test missing command field."""
        response = client.post('/api/command',
                               json={'other': 'field'})
        assert response.status_code == 400
    
    def test_index_page(self, client):
        """Test index page renders."""
        response = client.get('/')
        assert response.status_code == 200
        assert b'Text Agent API' in response.data


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
