
#!/usr/bin/env python3
"""
Email Parser Module

This module parses .eml files to extract newsletter content between
"TODAY'S ISSUE" and "THAT'S A WRAP" delimiters.
"""

import email
import os
from datetime import datetime
from typing import Dict, Any
import logging

class ContentParsingError(Exception):
    """Custom exception for missing content delimiters."""
    pass

def parse_email_file(file_path: str) -> Dict[str, Any]:
    """
    Parse an .eml file and extract newsletter content.

    Args:
        file_path: Path to the .eml file

    Returns:
        Dictionary containing:
        - subject: Email subject
        - date: Email date as datetime object
        - cleaned_html: HTML content between delimiters

    Raises:
        ContentParsingError: If delimiters are not found
        FileNotFoundError: If file doesn't exist
        ValueError: If email parsing fails
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Email file not found: {file_path}")

    with open(file_path, 'r', encoding='utf-8') as f:
        email_content = f.read()

    # Parse the email
    msg = email.message_from_string(email_content)

    # Extract subject and date
    subject = msg['subject'] or 'No Subject'
    date_str = msg['date'] or ''

    try:
        date = datetime.strptime(date_str, '%a, %d %b %Y %H:%M:%S %z') if date_str else None
    except (ValueError, TypeError):
        date = None

    # Find HTML body
    html_body = None
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type == 'text/html':
                html_body = part.get_payload(decode=True)
                if isinstance(html_body, bytes):
                    html_body = html_body.decode('utf-8')
                break
    elif msg.get_content_type() == 'text/html':
        html_body = msg.get_payload(decode=True)
        if isinstance(html_body, bytes):
            html_body = html_body.decode('utf-8')

    if not html_body:
        raise ValueError("No HTML content found in email")

    # Extract content between delimiters
    start_marker = "TODAY'S ISSUE"
    end_marker = "THAT'S A WRAP"

    start_idx = html_body.find(start_marker)
    end_idx = html_body.find(end_marker)

    if start_idx == -1 or end_idx == -1:
        raise ContentParsingError(
            f"Content delimiters not found. "
            f"Start marker '{start_marker}' at {start_idx}, "
            f"end marker '{end_marker}' at {end_idx}"
        )

    # Extract content between markers
    start_idx += len(start_marker)
    cleaned_html = html_body[start_idx:end_idx].strip()

    return {
        'subject': subject,
        'date': date,
        'cleaned_html': cleaned_html
    }

def main():
    """Main execution block for testing with reference email."""
    import sys
    import os

    # Look for reference email
    ref_path = os.path.join(os.path.dirname(__file__), '../../reference_material/reference.eml')

    if not os.path.exists(ref_path):
        print(f"Reference email not found at: {ref_path}")
        sys.exit(1)

    try:
        result = parse_email_file(ref_path)
        print(f"Successfully parsed email:")
        print(f"Subject: {result['subject']}")
        print(f"Date: {result['date']}")
        print(f"HTML content length: {len(result['cleaned_html'])} characters")
        print(f"Content preview: {result['cleaned_html'][:200]}...")
    except Exception as e:
        print(f"Error parsing reference email: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
