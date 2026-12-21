"""The MCP server against a real backend (skipped without one; see the --cspy-* options)."""

from __future__ import annotations

import json
import os
import sys

import anyio
import pytest
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from iar_cspy import Client

pytestmark = pytest.mark.live


@pytest.fixture()
def server(cspy_config):
    from iar_cspy_mcp import server

    client = Client(cspy_config, owns_backend=cspy_config.mode == "managed")
    server.set_client(client)
    yield server
    try:
        server.debugger_stop_session()
    finally:
        server.set_client(None)
        client.close()


def test_configure_start_and_breakpoint_roundtrip(server, cspy_launch):
    # Explicit lifecycle: resolve -> configure -> start.
    assert server.debugger_configure_session(json.dumps(cspy_launch))["ok"]
    assert server.debugger_start_smp_session()["ok"]

    bp = server.breakpoints_set_on_ule("main", 1)
    assert bp["valid"] is True and bp["id"] > 0
    assert any(entry["id"] == bp["id"] for entry in server.breakpoints_get_all())


def test_typed_breakpoints_and_the_log(server, cspy_launch):
    if cspy_launch.get("driver") != "Simulator":
        pytest.skip("The expected categories are the simulator's")
    assert server.debugger_configure_and_start_session(json.dumps(cspy_launch))["ok"]
    assert server.breakpoints_get_modes()[0] == "auto"
    assert server.breakpoints_set_code("commit_history")["category"] == "STD_CODE2"
    assert server.breakpoints_set_data("g_state", 3)["category"] == "STD_DATA2"
    server.breakpoints_set_log("phase_step", "phase {g_phase}")

    assert server.debugger_go_and_wait_for_core_state(desired_state=0, timeout_ms=10000)["ok"]
    assert any(line.startswith("[phase_step]") for line in server.debugger_get_log())


def test_discovery_and_read_only_calls(server, cspy_launch):
    out = server.debugger_configure_and_start_session(json.dumps(cspy_launch))
    assert out["ok"] and out["data"]["ranToSymbol"] is True

    assert server.debugger_get_version()
    assert server.debugger_is_online() is True
    services = server.listwindow_list_services("trace")
    assert services["ok"] and isinstance(services["data"]["services"], list)
    assert server.debugger_register_snapshot(limit=4)["returned"] == 4
    assert server.debugger_session_status()["data"]["core_states"] == [0]
    assert server.memory_read(0, 0, count=4)["byte_len"] == 4


def test_stack_works_headless(server, cspy_launch):
    # The stack makes the backend call back into a frontend; without an IDE, ours.
    assert server.debugger_configure_and_start_session(json.dumps(cspy_launch))["ok"]
    server.breakpoints_set_code("commit_history")
    assert server.debugger_go_and_wait_for_core_state(desired_state=0, timeout_ms=10000)["ok"]
    frames = [str(frame.get("functionName")) for frame in server.contextmanager_get_stack("", 0, 5)]
    assert "commit_history" in frames[0] and any("main" in name for name in frames[1:])
    assert "commit_history" in str(server.contextmanager_get_context_info("").get("functionName"))
    prompts = server.frontend_get_prompts()
    assert prompts["hosting"] is True
    json.dumps(prompts)


def cli_args(config) -> list[str]:
    if config.mode == "standalone":
        return ["--registry-uri", config.registry_uri]
    if config.iar_path is not None:
        return ["--iar-path", str(config.iar_path)]
    return ["--cspyserver2", str(config.cspy_executable)]


def test_mcp_protocol_over_stdio(cspy_config, cspy_launch):
    """The server as an MCP host runs it: a subprocess speaking MCP on stdio."""
    # The whole environment, as an MCP host passes its configured env: with env=None
    # the MCP SDK keeps only a few variables (HOME, PATH, ...), which drops the
    # license token (IAR_LMS_BEARER_TOKEN) the backend needs.
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "iar_cspy_mcp", *cli_args(cspy_config)], env=dict(os.environ)
    )

    async def run() -> None:
        async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
            await session.initialize()
            tools = {tool.name for tool in (await session.list_tools()).tools}
            assert {"debugger_configure_and_start_session", "breakpoints_set_on_ule"} <= tools

            async def call(name: str, **arguments: object) -> object:
                result = await session.call_tool(name, arguments)
                assert not result.isError, result.content
                return json.loads(result.content[0].text)

            started = await call("debugger_configure_and_start_session", launch_json=json.dumps(cspy_launch))
            assert started["ok"] is True
            bp = await call("breakpoints_set_on_ule", ule="main", access_type=1)
            assert bp["valid"] is True
            stopped = await call("debugger_stop_session")
            assert stopped["ok"] is True

    anyio.run(run)
