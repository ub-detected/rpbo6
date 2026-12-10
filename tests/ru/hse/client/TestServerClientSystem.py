import os
import shutil
import socket
import time
from pathlib import Path
from subprocess import PIPE, Popen, TimeoutExpired
from uuid import uuid4

import pytest

from ru.hse.client.Client import Client


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_for_server(process: Popen, log_path: Path, url: str) -> None:
    deadline = time.monotonic() + 15
    ready = f"Server is running on {url.replace('127.0.0.1', 'localhost')}"
    while time.monotonic() < deadline and process.poll() is None:
        if ready in log_path.read_text(encoding="utf-8", errors="replace"):
            return
        time.sleep(0.1)
    output = log_path.read_text(encoding="utf-8", errors="replace")
    raise RuntimeError(f"Java test server did not start at {url}:\n{output}")


def _stop_server(process: Popen) -> None:
    try:
        process.communicate("stop\n", timeout=5)
    except TimeoutExpired:
        process.terminate()
        try:
            process.wait(timeout=3)
        except TimeoutExpired:
            process.kill()
            process.wait()


class TestServerClientSystem:
    @pytest.fixture(scope="module")
    def server_for_tests(self, tmp_path_factory):
        if server_url := os.getenv("SERVER_URL"):
            yield server_url
            return

        java = shutil.which("java")
        if java is None:
            pytest.fail("Java is required for the system tests.")

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        port = _free_port()
        url = f"http://127.0.0.1:{port}"
        run_dir = tmp_path_factory.mktemp("java-server")
        log_path = run_dir / "server.log"
        jar = server_dir / "HomeTask04Java.jar"
        with log_path.open("w", encoding="utf-8") as log:
            process = Popen(
                [str(Path(java).resolve()), "-jar", str(jar), str(port)],
                cwd=run_dir,
                stdin=PIPE,
                stdout=log,
                stderr=log,
                text=True,
            )
            try:
                _wait_for_server(process, log_path, url)
                yield url
            finally:
                _stop_server(process)

    def test_client_register_success(self, server_for_tests):
        client = Client(server_for_tests, None)
        login = f"register_{uuid4().hex}"

        account = client.register(login, "somePassword")

        assert account is not None
        assert type(account.active_session) is int
        assert client.logout(account)

    def test_client_login_success(self, server_for_tests):
        client = Client(server_for_tests, None)
        login = f"relogin_{uuid4().hex}"
        account = client.register(login, "somePassword")
        assert account is not None
        assert client.logout(account)

        account = client.login(login, "somePassword")

        assert account is not None
        assert type(account.active_session) is int
        assert client.logout(account)

    def test_account_balance_round_trip(self, server_for_tests):
        client = Client(server_for_tests, None)
        account = client.register(f"balance_{uuid4().hex}", "somePassword")
        assert account is not None

        assert client.get_balance(account) == pytest.approx(0.0)
        assert client.deposit(account, 25.0) == pytest.approx(25.0)
        assert client.withdraw(account, 10.0) == pytest.approx(15.0)
        assert client.get_balance(account) == pytest.approx(15.0)
        assert client.logout(account)
