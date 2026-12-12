"""Bounded, synthetic two-app networking fixture for owned Azure Functions."""

import json
import os
import socket
import urllib.error
import urllib.request

import azure.functions as func
from azurefunctions.extensions.http.fastapi import JSONResponse, Request


app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@app.route(route="identity", methods=[func.HttpMethod.GET])
async def identity(req: Request) -> JSONResponse:
    hostname = socket.gethostname()
    return JSONResponse({
        "marker": os.environ.get("MSOBB_ROLE", "unset"),
        "pod": os.environ.get("WEBSITE_POD_NAME", ""),
        "hostname": hostname,
        "ip": socket.gethostbyname(hostname),
    })


@app.route(route="protected", methods=[func.HttpMethod.GET])
async def protected(req: Request) -> JSONResponse:
    return JSONResponse({"protected_marker": os.environ.get("MSOBB_PROTECTED_MARKER", "unset")})


@app.route(route="network", methods=[func.HttpMethod.GET])
async def network(req: Request) -> JSONResponse:
    """Call only the one owner supplied peer IP, on two fixed proxy ports and paths."""
    peer = os.environ.get("MSOBB_PEER_IP", "")
    if not peer:
        return JSONResponse({"error": "peer not configured"}, status_code=400)
    port = req.query_params.get("port", "")
    path = req.query_params.get("path", "")
    if port not in {"80", "28080"} or path not in {"state", "protected"}:
        return JSONResponse({"error": "request outside bounded test"}, status_code=400)
    route = "/admin/worker/state" if path == "state" else "/api/protected"
    url = f"http://{peer}:{port}{route}"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    request = urllib.request.Request(url, headers={"User-Agent": "MSOBB-owned-peer-boundary-test"})
    try:
        with opener.open(request, timeout=4) as response:
            body = response.read(2048).decode("utf-8", errors="replace")
            return JSONResponse({"status": response.status, "body": body})
    except urllib.error.HTTPError as error:
        body = error.read(2048).decode("utf-8", errors="replace")
        return JSONResponse({"status": error.code, "body": body})
    except Exception as error:
        return JSONResponse({"error_type": type(error).__name__, "error": str(error)[:200]})

