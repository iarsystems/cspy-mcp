"""Command line entry point: ``iar-cspy-mcp`` / ``python -m iar_cspy_mcp``."""

from __future__ import annotations

import argparse
import ipaddress
import logging
import os
import signal
import sys
import time

from iar_cspy import Client
from iar_cspy.cli import add_connection_arguments, config_from_args

from .server import mcp, set_client


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="iar-cspy-mcp",
        description="MCP server exposing the IAR C-SPY debugger (and IDE services) as tools.",
    )
    parser.add_argument(
        "--web",
        action="store_true",
        help="Run MCP server in HTTP mode (streamable-http) on 127.0.0.1 by default.",
    )
    parser.add_argument(
        "--web-port",
        type=int,
        default=None,
        help="Port to use with --web (default from MCP_PORT or 8000).",
    )
    parser.add_argument(
        "--probe-cspyserver2",
        action="store_true",
        help="Start the managed backend, print its registry info, then exit.",
    )
    add_connection_arguments(parser)
    return parser.parse_args(argv)


class _TraceFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(record.created))
        return f"[{ts}] [thrift] {record.getMessage()}"


def _enable_rpc_trace() -> None:
    """Trace every backend RPC to stderr, where MCP hosts collect server logs."""
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(_TraceFormatter())
    logger = logging.getLogger("iar_cspy.rpc")
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False


def _is_loopback(host: str) -> bool:
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host.strip("[]")).is_loopback
    except ValueError:  # a host name: it may resolve to anything
        return False


def _warn_if_exposed(host: str) -> None:
    """Warn when the HTTP transport listens beyond this machine: it has no authentication."""
    if not _is_loopback(host):
        print(
            f"WARNING: MCP_HOST={host} makes the MCP server reachable from the network. It has no "
            "authentication: anyone who can reach the port controls the debugger and the IDE project "
            "services. Use 127.0.0.1, or put an authenticating proxy in front of it. "
            "See Security in the README.",
            file=sys.stderr,
            flush=True,
        )


def main(argv: list[str] | None = None) -> None:
    args = _parse_args(argv)
    config = config_from_args(args)
    client = Client(config, owns_backend=True)
    set_client(client)
    _enable_rpc_trace()

    transport = os.getenv("MCP_TRANSPORT", "stdio")
    if args.web:
        transport = "streamable-http"
        mcp.settings.host = os.getenv("MCP_HOST", "127.0.0.1")
        if args.web_port is not None:
            mcp.settings.port = int(args.web_port)

    if config.mode == "managed":
        host, port = client.backend.start() or ("", 0)
        if args.probe_cspyserver2:
            print(f"Managed CSpyServer2 ready at {host}:{port}")
            print(f"Status: {client.backend.status()}")
            client.close()
            return

    # The IDE does not replay its logs: listen from the start, not from the
    # first logs_* call. Best effort; IDE service calls retry it.
    client.logs.auto_ensure()

    mount_path = os.getenv("MCP_MOUNT_PATH")
    if transport == "stdio":
        print("MCP server ready (stdio). Waiting for an MCP client connection...", file=sys.stderr, flush=True)
    else:
        _warn_if_exposed(mcp.settings.host)

    # uvicorn captures SIGTERM, shuts the server down, restores whatever handler
    # was installed beforehand and then re-raises the signal. With the default
    # disposition restored that kills the process outright, so neither the
    # finally below nor the atexit hooks ever run and the backend processes are
    # orphaned. Installing our own handler first means the one uvicorn restores
    # is this one, so the re-raise lands here and the backends get torn down.
    def _terminate(signum: int, _frame: object) -> None:
        client.close()
        signal.signal(signum, signal.SIG_DFL)
        os.kill(os.getpid(), signum)

    try:
        signal.signal(signal.SIGTERM, _terminate)
    except (ValueError, OSError):
        pass  # not the main thread, or unsupported on this platform

    try:
        mcp.run(transport=transport, mount_path=mount_path)
    finally:
        # Covers the exit paths that unwind normally, including Ctrl-C;
        # _terminate above covers SIGTERM. Both are idempotent.
        client.close()


if __name__ == "__main__":
    main()
