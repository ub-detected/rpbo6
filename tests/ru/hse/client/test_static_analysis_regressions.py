from unittest.mock import Mock, patch

import pytest
import requests

from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient


def test_response_body_round_trip():
    original = OperationResponse(0, {"balance": 12.5})
    decoded = OperationResponse.from_string(original.to_result_string())

    assert decoded.code == original.code
    assert decoded.body == original.body
    assert str(decoded) == "SUCCEED[{'balance': 12.5}]"


def test_invalid_response_returns_original_text():
    raw = "0|2|invalid base64"

    response = OperationResponse.from_string(raw)

    assert response.code == OperationResponse.UNDEFINED_ERROR
    assert response.body == raw


def test_unknown_registration_code_is_logged():
    auth = Mock()
    data = Mock()
    raw_response = OperationResponse(123)
    auth.register.return_value = raw_response
    manager = AccountManager(auth, data)

    assert manager.register("test_user", "demo") is None
    failure = manager.get_exceptions()[-1].response
    assert failure.code == OperationResponse.INCORRECT_RESPONSE
    assert failure.body is raw_response


def test_session_zero_can_be_opened_and_closed():
    auth = Mock()
    data = Mock()
    auth.register.return_value = OperationResponse(OperationResponse.SUCCEED, 0)
    auth.logout.return_value = OperationResponse(OperationResponse.SUCCEED)
    manager = AccountManager(auth, data)

    account = manager.register("test_user", "demo")

    assert account is not None
    assert account.active_session == 0
    assert manager.logout(account)
    auth.logout.assert_called_once_with("test_user", 0)


def test_api_keeps_tls_verification_and_sets_timeout():
    client = ApiClient("https://example.test")
    with patch("ru.hse.client.ApiClient.requests.post") as post:
        post.return_value.text = "0"
        result = client.deposit("test_user", 1, 25.0)

    assert result.code == OperationResponse.SUCCEED
    assert post.call_args.kwargs["timeout"] == (3.05, 10.0)
    assert post.call_args.kwargs.get("verify", True) is True


@pytest.mark.parametrize("error", [requests.ConnectionError, requests.Timeout])
def test_transport_errors_become_connection_errors(error):
    client = ApiClient("https://example.test")
    with patch("ru.hse.client.ApiClient.requests.post", side_effect=error):
        result = client.get_balance("test_user", 1)

    assert result.code == OperationResponse.CONNECTION_ERROR
