"""Shared Azure DevOps authentication and configuration utilities."""

from ..config import AZURE_ORGANIZATION, AZURE_PAT

API_VERSION = "7.0"


def get_auth() -> tuple:
    """Get Azure basic auth tuple (username, PAT)."""
    return ('', AZURE_PAT)


def get_base_url() -> str:
    """Get Azure DevOps base URL."""
    return f"https://dev.azure.com/{AZURE_ORGANIZATION}"
