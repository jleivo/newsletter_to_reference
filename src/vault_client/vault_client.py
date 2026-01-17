
import os
import json
import hvac
from typing import Dict, Any

class SecretManager:
    """
    A class to manage secrets retrieval from HashiCorp Vault.
    """

    def __init__(self, config_path: str = "/workspace/newsletter_to_reference/config/config.json"):
        """
        Initialize the SecretManager with configuration.

        Args:
            config_path: Path to the configuration JSON file
        """
        self.config_path = config_path
        self.config = self._load_config()
        self.client = None

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        try:
            with open(self.config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Return default configuration if file not found
            return {
                "vault_url": "http://localhost:8200",
                "secret_path": "secret/data/newsletter_bot"
            }

    def _get_vault_token(self) -> str:
        """Get Vault token from environment variable."""
        token = os.getenv('VAULT_TOKEN')
        if not token:
            raise ValueError("VAULT_TOKEN environment variable not set")
        return token

    def _connect_to_vault(self) -> hvac.Client:
        """Connect to HashiCorp Vault."""
        vault_url = self.config.get('vault_url', 'http://localhost:8200')
        token = self._get_vault_token()

        client = hvac.Client(url=vault_url, token=token)

        if not client.is_authenticated():
            raise ConnectionError("Failed to authenticate with Vault")

        return client

    def get_secrets(self) -> Dict[str, str]:
        """
        Retrieve secrets from Vault.

        Returns:
            Dictionary containing GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET,
            GMAIL_REFRESH_TOKEN, and OBSIDIAN_ROOT_PATH

        Raises:
            ConnectionError: If connection to Vault fails
            Exception: If secret retrieval fails
        """
        if not self.client:
            self.client = self._connect_to_vault()

        secret_path = self.config.get('secret_path', 'secret/data/newsletter_bot')

        try:
            # For KV v2 secrets, we need to read the data field
            response = self.client.secrets.kv.v2.read_secret_version(path=secret_path.split('/')[-1])

            data = response.get('data', {}).get('data', {})

            required_keys = ['GMAIL_CLIENT_ID', 'GMAIL_CLIENT_SECRET', 'GMAIL_REFRESH_TOKEN', 'OBSIDIAN_ROOT_PATH']

            # Check if all required keys are present
            missing_keys = [key for key in required_keys if key not in data]
            if missing_keys:
                raise KeyError(f"Missing required secrets: {', '.join(missing_keys)}")

            return {
                'GMAIL_CLIENT_ID': data['GMAIL_CLIENT_ID'],
                'GMAIL_CLIENT_SECRET': data['GMAIL_CLIENT_SECRET'],
                'GMAIL_REFRESH_TOKEN': data['GMAIL_REFRESH_TOKEN'],
                'OBSIDIAN_ROOT_PATH': data['OBSIDIAN_ROOT_PATH']
            }

        except Exception as e:
            raise Exception(f"Failed to retrieve secrets from Vault: {str(e)}")

if __name__ == "__main__":
    """Test real Vault connection when script is run directly."""
    try:
        manager = SecretManager()
        secrets = manager.get_secrets()

        # Mask secrets for display
        masked_secrets = {
            'GMAIL_CLIENT_ID': '***MASKED***',
            'GMAIL_CLIENT_SECRET': '***MASKED***',
            'GMAIL_REFRESH_TOKEN': '***MASKED***',
            'OBSIDIAN_ROOT_PATH': secrets['OBSIDIAN_ROOT_PATH']
        }

        print("Connection Successful!")
        print("Retrieved secrets:")
        for key, value in masked_secrets.items():
            print(f"  {key}: {value}")

    except Exception as e:
        print(f"Connection failed: {str(e)}")
