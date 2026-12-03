# Finding the endpoint a payload actually talks to

Use when a daemon's payload targets a URL that appears dead, when a login
client's form contract predates a portal upgrade, or before reporting a
dependency as missing.

## Rule: a dead endpoint is not a dead host

One failed request to one host:port proves only that *that endpoint* did
not answer. Hosts run captive portals, admin UIs and APIs on non-default
ports, and many sit behind a redirect to a different port and scheme.
Conclude "unreachable" only after the whole ladder below fails.

Classify every probe — the three outcomes are different diagnoses:

- **OPEN** — connection established; something is listening.
- **REFUSED** — the host sent a RST; it is reachable and *nothing* is
  listening on that port. Points at a moved service, not a dead host.
- **TIMEOUT** — packets dropped; the port is filtered or firewalled.

A single timed-out HTTP request is not evidence of absence.

## The ladder

1. **Liveness** — `ping -c2 -W2 HOST`. ICMP may be filtered, so a timeout
   is weak evidence.
2. **DNS** — `dig +short +time=3 +tries=1 @HOST google.com`. A DNS answer
   proves the host is alive at IP level, and tells you it serves DNS, i.e.
   it is an infrastructure box (router/firewall) rather than a plain web
   server.
3. **TCP ports** — a short list of plausible ports, probed concurrently
   with a 2–3s timeout each. See `scripts/probe-endpoints.py`.
4. **Follow redirects** — GET an open port with redirects *not* followed
   and read the `Location:` header. Port 80 routinely 301s to an HTTPS
   admin or portal port.
5. **Scrape the live contract** — fetch the final URL and extract the
   `<form>`, every `<input>`, and the session cookie name.

## Reading the results

- Only 53/80/443 open, everything else refused → infrastructure box; the
  portal UI is probably on an unusual port.
- 301 from `:80` to `:NNNN` → that is the real service port.
- Expected port times out while `:80` is open → the app's URL is stale,
  the host is fine.

## Comparing the app against the live form

A client that posts to a portal encodes a **form contract**: URL, method,
field names, CSRF token, session cookie. Upgrades change that contract
silently — the server ignores the old field names and returns 200 with a
re-rendered form, so status-code checks report a false success.

Build the comparison explicitly rather than by memory:

| Aspect | Where to read it | Typical mismatch |
|---|---|---|
| URL + scheme | `<form action=...>` or the `Location:` header | http→https, port change |
| Field names | every `<input name=...>` | `auth_user` vs `usernamefld` |
| Submit field | `<input type=submit name=... value=...>` | missing `login=Sign In` |
| CSRF token | hidden input, name varies per deploy | token absent → rejected |
| Session | `Set-Cookie` on the GET, resent on the POST | fresh session each request |

Workflow: GET (collect cookie + token) → POST with the same session → read
the response's **visible text**, not its status. A portal returns 200 for a
rejected login and shows the rejection as page text ("Username or Password
incorrect"), so status-only checking reports success. Strip
scripts/styles/tags to extract the message.

## Pitfalls

- Do not conclude a dependency is missing from one timed-out request.
- Do not treat HTTP 200 as login success.
- Do not trust the client's hardcoded URL; the server is the authority.
- Do not mutate the user's own script to fit a discovered contract — add a
  wrapper or a separate client beside it and keep their repo byte-identical.
- Keep probes bounded: a short port list and a finite timeout. The goal is
  to locate one known service, not to sweep a host.
