"""Tests for gmail_client.save_token."""

import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))


def _creds(json_text: str) -> MagicMock:
    creds = MagicMock()
    creds.to_json.return_value = json_text
    return creds


def test_save_token_replaces_contents(tmp_path):
    import gmail_client

    token = tmp_path / "gmail_token.json"
    token.write_text('{"old": 1}', encoding="utf-8")
    gmail_client.save_token(token, _creds('{"new": 1}'))

    assert token.read_text(encoding="utf-8") == '{"new": 1}'
    assert list(tmp_path.iterdir()) == [token]


def test_save_token_failed_write_keeps_old_token(tmp_path):
    """A failed write (e.g. disk full) must not leave an empty token behind."""
    import gmail_client

    token = tmp_path / "gmail_token.json"
    token.write_text('{"old": 1}', encoding="utf-8")
    real_write = Path.write_text

    def failing_write(self, *args, **kwargs):
        real_write(self, "", encoding="utf-8")  # truncated, as on ENOSPC
        raise OSError(28, "No space left on device")

    with patch.object(Path, "write_text", failing_write):
        with pytest.raises(OSError):
            gmail_client.save_token(token, _creds('{"new": 1}'))

    assert token.read_text(encoding="utf-8") == '{"old": 1}'
    assert list(tmp_path.iterdir()) == [token]
