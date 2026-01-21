
import os
import unittest
from unittest.mock import patch, MagicMock
from src.vault_client.vault_client import SecretManager

class TestSecretManager(unittest.TestCase):
    """Test cases for SecretManager class."""

    def setUp(self):
        """Set up test environment."""
        # Set a fake vault token for testing
        os.environ['VAULT_TOKEN'] = 'test-token-12345'

        # Create a mock configuration
        self.mock_config = {
            'vault_url': 'http://localhost:8200',
            'secret_path': 'secret/data/newsletter_bot'
        }

        # Create a mock secret response
        self.mock_secret_response = {
            'data': {
                'data': {
                    'GMAIL_CLIENT_ID': 'test-client-id',
                    'GMAIL_CLIENT_SECRET': 'test-client-secret',
                    'GMAIL_REFRESH_TOKEN': 'test-refresh-token',
                    'OBSIDIAN_ROOT_PATH': '/test/obsidian/path'
                }
            }
        }

    def tearDown(self):
        """Clean up after tests."""
        if 'VAULT_TOKEN' in os.environ:
            del os.environ['VAULT_TOKEN']

    @patch('hvac.Client')
    def test_get_secrets_success(self, mock_hvac_client):
        """Test successful secret retrieval."""
        # Setup mock client
        mock_client_instance = MagicMock()
        mock_hvac_client.return_value = mock_client_instance
        mock_client_instance.is_authenticated.return_value = True

        # Setup mock secret reading
        mock_client_instance.secrets.kv.v2.read_secret_version.return_value = self.mock_secret_response

        # Test
        manager = SecretManager()
        result = manager.get_secrets()

        # Assertions
        self.assertEqual(result['GMAIL_CLIENT_ID'], 'test-client-id')
        self.assertEqual(result['GMAIL_CLIENT_SECRET'], 'test-client-secret')
        self.assertEqual(result['GMAIL_REFRESH_TOKEN'], 'test-refresh-token')
        self.assertEqual(result['OBSIDIAN_ROOT_PATH'], '/test/obsidian/path')

        # Verify the mock was called correctly
        mock_client_instance.secrets.kv.v2.read_secret_version.assert_called_once_with(path='newsletter_bot')

    @patch('hvac.Client')
    def test_get_secrets_missing_keys(self, mock_hvac_client):
        """Test handling of missing secret keys."""
        # Setup mock client
        mock_client_instance = MagicMock()
        mock_hvac_client.return_value = mock_client_instance
        mock_client_instance.is_authenticated.return_value = True

        # Setup mock secret response with missing keys
        mock_secret_response_missing = {
            'data': {
                'data': {
                    'GMAIL_CLIENT_ID': 'test-client-id',
                    # Missing other keys
                }
            }
        }
        mock_client_instance.secrets.kv.v2.read_secret_version.return_value = mock_secret_response_missing

        # Test
        manager = SecretManager()
        with self.assertRaises(Exception) as context:
            manager.get_secrets()

        # Verify the error message contains the missing keys
        self.assertIn('Missing required secrets', str(context.exception))

    @patch('hvac.Client')
    def test_get_secrets_authentication_failure(self, mock_hvac_client):
        """Test handling of authentication failure."""
        # Setup mock client that fails authentication
        mock_client_instance = MagicMock()
        mock_hvac_client.return_value = mock_client_instance
        mock_client_instance.is_authenticated.return_value = False

        # Test
        manager = SecretManager()
        with self.assertRaises(ConnectionError) as context:
            manager.get_secrets()

        # Verify the error message
        self.assertIn('Failed to authenticate', str(context.exception))

    @patch('hvac.Client')
    def test_get_secrets_connection_error(self, mock_hvac_client):
        """Test handling of connection errors."""
        # Setup mock client that raises exception
        mock_client_instance = MagicMock()
        mock_hvac_client.return_value = mock_client_instance
        mock_client_instance.is_authenticated.return_value = True
        mock_client_instance.secrets.kv.v2.read_secret_version.side_effect = Exception("Connection failed")

        # Test
        manager = SecretManager()
        with self.assertRaises(Exception) as context:
            manager.get_secrets()

        # Verify the error message
        self.assertIn('Failed to retrieve secrets', str(context.exception))

    def test_vault_token_not_set(self):
        """Test handling of missing VAULT_TOKEN environment variable."""
        # Remove the token from environment
        if 'VAULT_TOKEN' in os.environ:
            del os.environ['VAULT_TOKEN']

        # Test
        manager = SecretManager()
        with self.assertRaises(ValueError) as context:
            manager.get_secrets()

        # Verify the error message
        self.assertIn('VAULT_TOKEN environment variable not set', str(context.exception))

    @patch('builtins.open', create=True)
    def test_config_file_not_found(self, mock_open):
        """Test handling of missing config file."""
        # Make open raise FileNotFoundError
        mock_open.side_effect = FileNotFoundError("Config file not found")

        # Test - should use default configuration
        manager = SecretManager(config_path="/nonexistent/path.json")
        self.assertEqual(manager.config['vault_url'], 'http://localhost:8200')
        self.assertEqual(manager.config['secret_path'], 'secret/data/newsletter_bot')

if __name__ == "__main__":
    unittest.main()
