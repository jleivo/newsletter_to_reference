

# Vault Client Module

This module provides functionality to retrieve application secrets from HashiCorp Vault.

## Configuration

### Required Configuration

1. **Environment Variable**:
   - `VAULT_TOKEN`: Your HashiCorp Vault token
   - Set this in your environment: `export VAULT_TOKEN="your-vault-token"`

2. **Configuration File**:
   - Location: `config/config.json`
   - Default content:
     ```json
     {
       "vault_url": "http://localhost:8200",
       "secret_path": "secret/data/newsletter_bot"
     }
     ```
   - You can override these values by modifying the file

### Adding Secrets to HashiCorp Vault

To add the required secrets to your Vault, use these commands:

```bash
# Set the Vault token environment variable
export VAULT_TOKEN="your-vault-token"

# Write secrets to Vault (KV v2)
vault kv put secret/newsletter_bot \
    GMAIL_CLIENT_ID="your-client-id" \
    GMAIL_CLIENT_SECRET="your-client-secret" \
    GMAIL_REFRESH_TOKEN="your-refresh-token" \
    OBSIDIAN_ROOT_PATH="/path/to/obsidian/vault"
```

### Required Secrets

The following secrets must be present in Vault at the specified path:

- `GMAIL_CLIENT_ID`: Google OAuth client ID
- `GMAIL_CLIENT_SECRET`: Google OAuth client secret
- `GMAIL_REFRESH_TOKEN`: Google OAuth refresh token
- `OBSIDIAN_ROOT_PATH`: Path to your Obsidian vault directory

## Usage

```python
from src.vault_client.vault_client import SecretManager

# Set environment variable first
import os
os.environ['VAULT_TOKEN'] = 'your-vault-token'

# Get secrets
manager = SecretManager()
secrets = manager.get_secrets()

print(secrets['GMAIL_CLIENT_ID'])
print(secrets['GMAIL_CLIENT_SECRET'])
print(secrets['GMAIL_REFRESH_TOKEN'])
print(secrets['OBSIDIAN_ROOT_PATH'])
```

## Testing

Run the unit tests:
```bash
python -m unittest tests.test_vault_client -v
```

Run the real connection test:
```bash
python src/vault_client/vault_client.py
```

## Error Handling

The module provides clear error messages for:
- Missing VAULT_TOKEN environment variable
- Vault authentication failures
- Connection errors
- Missing required secrets

All errors are handled gracefully without exposing sensitive information.
