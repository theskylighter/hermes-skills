#!/usr/bin/env python3
"""Locate the endpoint a payload actually talks to.

Usage:
    scripts/probe-endpoints.py HOST [PORT ...]
    scripts/probe-endpoints.py 172.16.1.3 80 443 8002 4999
    scripts/probe-endpoints.py 172.16.1.3 --default

Prints one line per port classified as OPEN / refused / timeout, then for
every OPEN port does a GET and reports the status and any Location:
redirect. Distinguishing OPEN from refused is the point: a refused port
means the host is alive with nothing listening, a timeout means filtered.

Never prints credentials and never mutates anything -- read-only probes.
"""
import concurrent.futures
import socket
import sys
import time

DEFAULT_PORTS = [
    80, 443, 8002, 8080, 8081, 8888, 3000, 5000, 8000, 8001, 4999,
    444, 2082, 2083, 6969, 7547, 8443, 9000, 10000, 10001, 53, 22,
]


def probe(host: str, port: int, timeout: float = 3.0):
    """Return (port, status, detail) for one TCP connect."""
    s = socket.socket()
    s.settimeout(timeout)
    t0 = time.time()
    try:
        s.connect((host, port))
        return port, "OPEN", f"{time.time() - t0:.2f}s"
    except socket.timeout:
        return port, "timeout", f"{time.time() - t0:.2f}s"
    except ConnectionRefusedError:
        return port, "refused", f"{time.time() - t0:.2f}s"
    except OSError as e:
        return port, type(e).__name__, str(e)[:60]
    finally:
        s.close()


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def get(url: str, timeout: float = 8.0):
    """GET a URL without following redirects; return (status, location, len)."""
    try:
        import ssl
        import urllib.request

        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(url, headers={"User-Agent": "endpoint-probe"})
        opener = urllib.request.build_opener(
            urllib.request.HTTPSHandler(context=ctx), _NoRedirect()
        )
        with opener.open(req, timeout=timeout) as r:
            body = r.read()
            return r.status, r.headers.get("Location"), len(body)
    except Exception as e:
        return None, None, f"{type(e).__name__}: {str(e)[:80]}"


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2

    host = args[0]
    rest = args[1:]
    if rest and rest[0] == "--default":
        ports = DEFAULT_PORTS
    else:
        ports = [int(p) for p in rest if p.isdigit()] or DEFAULT_PORTS

    print(f"probing {host} on {len(ports)} ports ...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
        results = list(ex.map(lambda p: probe(host, p), ports))

    open_ports = []
    for port, status, detail in sorted(results):
        flag = "  <<< OPEN" if status == "OPEN" else ""
        print(f"  {port:>6}: {status:10} {detail}{flag}")
        if status == "OPEN":
            open_ports.append(port)

    for port in open_ports:
        for scheme in ("http", "https"):
            url = f"{scheme}://{host}:{port}/"
            status, loc, size = get(url)
            if status is None:
                print(f"  GET {url} -> {size}")
                continue
            note = f" -> {loc}" if loc else ""
            print(f"  GET {url} -> HTTP {status}{note} len={size}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
