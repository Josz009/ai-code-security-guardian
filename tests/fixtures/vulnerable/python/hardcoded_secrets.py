"""Test fixture: Hardcoded secrets."""

import boto3

# VULNERABLE: Hardcoded AWS credentials
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"

def connect_to_s3():
    """Connect to S3 with hardcoded credentials."""
    client = boto3.client(
        's3',
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY
    )
    return client

# VULNERABLE: Hardcoded secret key
SECRET_KEY = "super-secret-key-12345"
API_TOKEN = "abc123def456ghi789"

class Config:
    """App configuration with hardcoded secrets."""
    # VULNERABLE: Hardcoded database password
    DATABASE_URL = "postgresql://admin:password123@localhost/mydb"
    SECRET_KEY = "hardcoded-secret-key"
