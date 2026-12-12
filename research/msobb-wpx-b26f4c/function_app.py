"""Bounded, synthetic two-app networking fixture for owned Azure Functions."""

import json
import os
import socket
import fcntl
import struct
import urllib.error
import urllib.request

import azure.functions as func
from azurefunctions.extensions.http.fastapi import JSONResponse, Request


app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


def _interface_ips():
    result = {}
    for _, name in socket.if_nameindex():
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as channel:
                packed = fcntl.ioctl(channel.fileno(), 0x8915, struct.pack("256s", name.encode()[:15]))
                result[name] = socket.inet_ntoa(packed[20:24])
        except OSError:
            pass
    return result


def _listening_ports():
    ports = set()
    for path in ("/proc/net/tcp", "/proc/net/tcp6"):
        try:
            with open(path, encoding="ascii") as source:
                for row in list(source)[1:]:
                    fields = row.split()
                    if fields[3] == "0A":
                        ports.add(int(fields[1].split(":")[1], 16))
        except OSError:
            pass
    return sorted(ports)


@app.route(route="identity", methods=[func.HttpMethod.GET])
async def identity(req: Request) -> JSONResponse:
    hostname = socket.gethostname()
    return JSONResponse({
        "fixture_version": "v3",
        "marker": os.environ.get("MSOBB_ROLE", "unset"),
        "pod": os.environ.get("WEBSITE_POD_NAME", ""),
        "hostname": hostname,
        "ip": socket.gethostbyname(hostname),
        "interface_ips": _interface_ips(),
        "listening_ports": _listening_ports(),
    })


@app.route(route="protected", methods=[func.HttpMethod.GET])
async def protected(req: Request) -> JSONResponse:
    return JSONResponse({"protected_marker": os.environ.get("MSOBB_PROTECTED_MARKER", "unset")})


@app.route(route="network", methods=[func.HttpMethod.GET])
async def network(req: Request) -> JSONResponse:
    """Call only the one owner supplied peer IP, on two fixed proxy ports and paths."""
    allowed_peers = set(filter(None, os.environ.get("MSOBB_PEER_IPS", os.environ.get("MSOBB_PEER_IP", "")).split(",")))
    peer = req.query_params.get("peer") or next(iter(allowed_peers), "")
    if peer not in allowed_peers:
        return JSONResponse({"error": "peer not configured"}, status_code=400)
    port = req.query_params.get("port", "")
    path = req.query_params.get("path", "")
    if (port, path) not in {("80", "state"), ("28080", "protected"), ("9912", "marker")}:
        return JSONResponse({"error": "request outside bounded test"}, status_code=400)
    route = {"state": "/admin/worker/state", "protected": "/api/protected", "marker": "/marker"}[path]
    url = f"http://{peer}:{port}{route}"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    request = urllib.request.Request(url, headers={"User-Agent": "MSOBB-owned-peer-boundary-test"})
    try:
        with opener.open(request, timeout=4) as response:
            body = response.read(2048).decode("utf-8", errors="replace")
            return JSONResponse({"target_ip": peer, "status": response.status, "body": body})
    except urllib.error.HTTPError as error:
        body = error.read(2048).decode("utf-8", errors="replace")
        return JSONResponse({"target_ip": peer, "status": error.code, "body": body})
    except Exception as error:
        return JSONResponse({"target_ip": peer, "error_type": type(error).__name__, "error": str(error)[:200]})

