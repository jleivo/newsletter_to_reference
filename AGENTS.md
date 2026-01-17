# AGENTS.md - Repository Guidelines for AI Coding Agents

## 1. Project Overview
**Goal:** Build a modular Python automation system running on a Raspberry Pi (Linux).
**Function:** Automatically fetch specific newsletter emails from Gmail, parse the HTML content (specifically between "TODAY'S ISSUE" and "THAT'S A WRAP"), download linked images locally, convert the content to Markdown, and save it to an Obsidian vault.

## 2. Operational Environment & Constraints
* **OS:** Raspberry Pi OS (Linux). All file paths must use `os.path` or `pathlib` for Linux compatibility.
* **Language:** Python 3.10+.
* **Secrets Management:** HashiCorp Vault (running locally). Secrets must never be hardcoded.
* **Network:** The system acts as a client. It initiates requests to Gmail API and image URLs.
* **Storage:** Local filesystem access to the Obsidian Vault directory.

## 3. Directory Structure
You must strictly adhere to this file structure. Do not create files outside your assigned directory unless instructed.

```text
project_root/
├── AGENTS.md               # This file
├── requirements.txt        # Shared dependencies
├── config/                 # Non-secret config (YAML/JSON)
├── reference_material/     # Test data
│   └── reference.eml       # REAL .eml file for integration testing
├── src/                    # Source Code
│   ├── __init__.py
│   ├── vault_client.py     # Module 1
│   ├── gmail_fetcher.py    # Module 2
│   ├── email_parser.py     # Module 3
│   ├── image_manager.py    # Module 4
│   ├── markdown_gen.py     # Module 5
│   └── orchestrator.py     # Module 6 (Main Entry)
└── tests/                  # Test Suite
    ├── __init__.py
    ├── test_vault_client.py
    ├── test_gmail_fetcher.py
    ├── test_email_parser.py
    ├── test_image_manager.py
    └── test_markdown_gen.py

4. Development Workflow
    Branching: Work on a feature branch named feature/<module_name>.
    Dependencies: If you need a library, append it to requirements.txt.
    Testing:
        Unit Tests: Use pytest. Mock external calls (API requests, network).
        Integration Tests: Use reference_material/reference.eml to test against real data formats where applicable.
    Code Style:
        Follow PEP 8.
        Use Type Hinting (typing.List, typing.Dict, etc.) for all function signatures.
        Include docstrings for classes and methods.

5. Module Data Contracts

To ensure modularity, you must adhere to these Input/Output definitions.
Module 1: Vault Client (src/vault_client.py)

    Input: Vault URL (default localhost), Token (env variable VAULT_TOKEN).
    Output: Dict[str, str] containing:
        GMAIL_CLIENT_ID
        GMAIL_CLIENT_SECRET
        GMAIL_REFRESH_TOKEN
        OBSIDIAN_ROOT_PATH

Module 2: Gmail Fetcher (src/gmail_fetcher.py)
    Input: Credentials Dictionary (from Module 1), Search Query (str).
    Output: List[str] (A list of absolute file paths to temporary .eml files downloaded).

Module 3: Email Parser (src/email_parser.py)
    Input: File Path (str) to an .eml file.
    Logic:
        Extract content ONLY between "TODAY'S ISSUE" and "THAT'S A WRAP".
        Throw ContentParsingError if delimiters are not found.
    Output: Dict[str, Any] containing:
        subject: str
        date: datetime object
        cleaned_html: str (The HTML string sliced between the delimiters)

Module 4: Image Manager (src/image_manager.py)
    Input: html_content (str), target_directory (str).
    Logic:
        Find <img> tags.
        Download images to target_directory.
        Rename images to hash/UUID.
        Update HTML src to local relative path.
    Output: Tuple[str, List[str]]:
        [0] Modified HTML string.
        [1] List of downloaded file paths.

Module 5: Markdown Generator (src/markdown_gen.py)
    Input: html_content (str).
    Output: markdown_content (str).

6. Testing Guidelines

    Mocking: All network requests (Gmail API, Vault HTTP, Image Downloads) must be mocked in tests/.
    Real Data: When testing logic (Parser, Markdown conversion), load reference_material/reference.eml to prove your code handles the real file format correctly.

7. Error Handling

    Do not crash silently. Raise specific exceptions (e.g., VaultConnectionError, GmailAuthError).
    Logging: Use Python's logging module. Print to console (stdout).
