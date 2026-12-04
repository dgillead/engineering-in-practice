from unittest.mock import patch
from app.agent.client import create_openai_client

def test_openai_client_configures_timeout_and_retries():
    with patch("app.agent.client.OpenAI") as mock_openai:
        client = create_openai_client(
            api_key="test-api-key"
        )

    mock_openai.assert_called_once_with(
        api_key="test-api-key",
        timeout=60.0,
        max_retries=1
    )

    assert client is mock_openai.return_value
