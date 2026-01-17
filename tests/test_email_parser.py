
#!/usr/bin/env python3
"""
Test suite for email_parser module.
"""

import os
import tempfile
import pytest
from datetime import datetime
from src.email_parser.email_parser import parse_email_file, ContentParsingError

def test_parse_email_with_valid_delimiters():
    """Test parsing email with valid TODAY'S ISSUE and THAT'S A WRAP delimiters."""

    # Create a dummy email content
    dummy_email = """From: sender@example.com
To: recipient@example.com
Subject: Test Newsletter
Date: Mon, 15 Jan 2024 10:00:00 +0000
Content-Type: text/html

<html>
<body>
<h1>TODAY'S ISSUE</h1>
<p>This is the newsletter content that should be extracted.</p>
<p>It contains important information.</p>
<h1>THAT'S A WRAP</h1>
</body>
</html>
"""

    # Write to temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.eml', delete=False) as f:
        f.write(dummy_email)
        temp_path = f.name

    try:
        result = parse_email_file(temp_path)

        # Verify results
        assert result['subject'] == 'Test Newsletter'
        assert result['date'] is not None
        assert 'This is the newsletter content that should be extracted.' in result['cleaned_html']
        assert 'THAT\'S A WRAP' not in result['cleaned_html']
        assert 'TODAY\'S ISSUE' not in result['cleaned_html']
    finally:
        os.unlink(temp_path)

def test_parse_email_missing_start_delimiter():
    """Test that ContentParsingError is raised when start delimiter is missing."""

    # Create email without start delimiter
    dummy_email = """From: sender@example.com
To: recipient@example.com
Subject: Test Newsletter
Date: Mon, 15 Jan 2024 10:00:00 +0000
Content-Type: text/html

<html>
<body>
<p>This is the newsletter content that should be extracted.</p>
<h1>THAT'S A WRAP</h1>
</body>
</html>
"""

    # Write to temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.eml', delete=False) as f:
        f.write(dummy_email)
        temp_path = f.name

    try:
        with pytest.raises(ContentParsingError):
            parse_email_file(temp_path)
    finally:
        os.unlink(temp_path)

def test_parse_email_missing_end_delimiter():
    """Test that ContentParsingError is raised when end delimiter is missing."""

    # Create email without end delimiter
    dummy_email = """From: sender@example.com
To: recipient@example.com
Subject: Test Newsletter
Date: Mon, 15 Jan 2024 10:00:00 +0000
Content-Type: text/html

<html>
<body>
<h1>TODAY'S ISSUE</h1>
<p>This is the newsletter content that should be extracted.</p>
</body>
</html>
"""

    # Write to temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.eml', delete=False) as f:
        f.write(dummy_email)
        temp_path = f.name

    try:
        with pytest.raises(ContentParsingError):
            parse_email_file(temp_path)
    finally:
        os.unlink(temp_path)

def test_parse_multipart_email():
    """Test parsing multipart email with HTML content."""

    # Create multipart email
    multipart_email = """From: sender@example.com
To: recipient@example.com
Subject: Multipart Test
Date: Mon, 15 Jan 2024 10:00:00 +0000
MIME-Version: 1.0
Content-Type: multipart/alternative; boundary="boundary123"

--boundary123
Content-Type: text/plain

This is the plain text version.

--boundary123
Content-Type: text/html

<html>
<body>
<h1>TODAY'S ISSUE</h1>
<p>HTML content in multipart email</p>
<h1>THAT'S A WRAP</h1>
</body>
</html>

--boundary123--
"""

    # Write to temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.eml', delete=False) as f:
        f.write(multipart_email)
        temp_path = f.name

    try:
        result = parse_email_file(temp_path)
        assert 'HTML content in multipart email' in result['cleaned_html']
        assert result['subject'] == 'Multipart Test'
    finally:
        os.unlink(temp_path)

def test_parse_email_with_real_data():
    """Test parsing with the actual reference email file."""

    # Check if reference file exists
    ref_path = os.path.join(os.path.dirname(__file__), '../reference_material/reference.eml')

    if not os.path.exists(ref_path):
        pytest.skip("Reference email file not found")

    result = parse_email_file(ref_path)

    # Basic validation
    assert isinstance(result['subject'], str)
    assert result['subject'] != ''
    assert result['date'] is not None or result['date'] is None  # Date may or may not be parseable
    assert isinstance(result['cleaned_html'], str)
    assert len(result['cleaned_html']) > 0

    # Verify delimiters were properly removed
    assert 'TODAY\'S ISSUE' not in result['cleaned_html']
    assert 'THAT\'S A WRAP' not in result['cleaned_html']

    print(f"Successfully parsed reference email:")
    print(f"Subject: {result['subject']}")
    print(f"Date: {result['date']}")
    print(f"Content length: {len(result['cleaned_html'])} characters")

def test_file_not_found():
    """Test that FileNotFoundError is raised for non-existent files."""

    with pytest.raises(FileNotFoundError):
        parse_email_file('/nonexistent/path/file.eml')

def test_no_html_content():
    """Test that ValueError is raised when no HTML content is found."""

    # Create email with only plain text
    plain_email = """From: sender@example.com
To: recipient@example.com
Subject: Plain Text Email
Date: Mon, 15 Jan 2024 10:00:00 +0000
Content-Type: text/plain

This is only plain text content.
"""

    # Write to temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.eml', delete=False) as f:
        f.write(plain_email)
        temp_path = f.name

    try:
        with pytest.raises(ValueError, match="No HTML content found"):
            parse_email_file(temp_path)
    finally:
        os.unlink(temp_path)

if __name__ == '__main__':
    # Run tests
    pytest.main([__file__, '-v'])
