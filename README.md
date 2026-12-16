# wifi-cli

CLI + agent skill for the **Netlink / V-SOL HG323RGW** (XPON + 1GE + 1FE + WiFi 4 HGU ONT) router portal at **http://192.168.1.1/**.

## Supported router

Built for and verified live on a **Netlink / V-SOL HG323RGW** — an XPON (GPON/EPON) + 1GE + 1FE + WiFi 4 HGU ONT.

| Field | Value |
|---|---|
| Brand / model | Netlink / V-SOL **HG323RGW** (XPON + 1GE + 1FE + WiFi 4 HGU ONT) |
| Web UI model string | `XPON+1GE+1FE+WiFi` |
| Hardware version | `V3.1` |
| Software version | `V3.0.00-240926` |
| Management UI | BOA HTTP server + jQuery "new web" UI at `http://192.168.1.1/` (`/boaform/getASPdata/*`, CSRF `FMask`) |
| Wi-Fi | 2.4 GHz 802.11b/g/n (tested unit has no 5 GHz radio; 5G/CATV/VoIP controls exist in the UI but are inactive/empty on this unit) |
| Other features | EPON/GPON WAN (PPPoE, IPv4+IPv6), 1× GE + 1× FE LAN, DHCPv4/DHCPv6/RA, NAT/port forwarding, firewall/MAC/URL/port filters, QoS, DDNS, TR-069, diagnostics |

> Only model/version details are listed here; no serial numbers, MAC addresses, IP addresses, SSIDs, credentials, or configuration exports from any particular device are included in this repository.

The full web UI was reverse-engineered from the router's own live JavaScript (and a matching firmware web tree) into a machine-readable catalog: **41 control pages, 143 actions, 137 read endpoints** (43 actions flagged destructive). See `docs/CONTROLS.md` for the full list.

---

## Quick start

```bash
wifi-cli auth status --json     # check if logged in
wifi-cli status                 # device, WAN, PON, DHCP leases, WiFi, CATV
wifi-cli clients                # DHCP leases + live wireless clients
wifi-cli wifi show              # 2.4G/5G config + status (secrets masked)
wifi-cli lan                    # LAN/DHCP/reservations/IPv6/RA
wifi-cli backup                 # export config XML (safe read-only)

wifi-cli pages                  # all controls
wifi-cli actions net_lan        # actions on the LAN page
wifi-cli action net_lan.lan_save_ipv4
wifi-cli page net_lan           # read all data endpoints of a page
```

No third-party Python packages are required (Python 3.10+ stdlib only). The launcher lives at `bin/wifi-cli` and is symlinked to `~/.local/bin/wifi-cli`. To install elsewhere: `pip install .` (exposes the `wifi-cli` entry point).

The agent skill is installed at `~/.config/opencode/skills/wifi-router/SKILL.md` (copy in `skill/SKILL.md`). It teaches an OpenCode agent to log in through the browser, wait for the user, capture auth, then operate the CLI with the safety rules below.

---

## Authentication (important quirk)

On this firmware the login session is tracked **server-side by client source IP**; the live portal issued **no `sessionid` cookie** (no `Set-Cookie` on `POST /boaform/admin/formLogin`, `document.cookie` empty, and plain `curl`/CLI requests from the same host worked after a browser login). Login only posts `username` + `password`; the captcha is client-side JS and is not sent.

**Browser login flow (preferred, what the skill automates):**

1. Open `http://192.168.1.1/` in a visible browser tab.
2. User logs in (username, password, captcha).
3. Wait for the dashboard to load.
4. **Close the tab** (don't click Logout). The dashboard JS runs a timer that auto-submits `formLogout` ~295 s after its last page load; closing the tab stops that timer while the server-side session remains usable by the CLI on the same machine.
5. `wifi-cli auth status --json` → should show `authenticated: true` and "source-IP session". No cookie needs to be copied.

**Cookie-based builds:** some BOA builds issue `Set-Cookie: sessionid=...; Path=/` (possibly `HttpOnly`). The CLI accepts and sends it automatically. Capture possibilities: `document.cookie` (if not HttpOnly), the browser network log for `POST /boaform/admin/formLogin`, or DevTools; then save without shell-echoing:

```bash
printf '%s' 'sessionid=<value>' | wifi-cli auth set-cookie
```

**Terminal fallback:** `wifi-cli auth login -u <user>` prompts for the password (or `WIFI_CLI_PASSWORD` env), captures a `sessionid` cookie if returned, and saves the session. `DEFAULT_PASSWD` means the router is forcing a default-password change on `FT_Login.html` — that must be completed in the browser first.

Other auth commands: `wifi-cli auth logout` (POST `/boaform/admin/formLogout` with CSRF + clear local state), `wifi-cli auth clear`.

State is stored at `~/.local/state/wifi-cli/session.json` (mode 600, override dir with `WIFI_CLI_STATE_DIR`). Cookies are never printed.

---

## Safety model

The router is never modified by read commands.

- `wifi-cli apply <page.action> ...` is a **dry run** unless `--apply` is passed. Dry run prints the exact target URL and fields that would be sent.
- With `--apply`, the CLI first exports the config via `formMgmConfig` (raw-socket handling for BOA's headerless HTTP/0.9 response) and saves it as `pre-action-<timestamp>.xml` in `~/.local/state/wifi-cli/backups/` (dir 700, file 600). **If the backup fails, the change is aborted.**
- Actions flagged destructive (reboot, factory reset, config upload/restore, firmware upload, port mirror, capture start/stop, log clear, WAN/VLAN delete, etc.) additionally require `--allow-destructive`; the CLI refuses before backup/POST otherwise.
- Every POST (except login) gets a fresh CSRF token: `GET /boaform/getASPdata/FMask` → `csrfMask=<token>`; if the router replies `CSRF TOKEN ERROR`, the CLI refreshes the token and retries once.
- `wifi-cli backup` is read-only and safe to run anytime. Config exports contain plaintext secrets (passwords/PSKs) — they are saved 600 and should not be committed or pasted.
- `wifi-cli wifi show` and `wifi-cli wifi security` mask PSK/passphrase values by default (`--show-secrets` reveals them).

### Generic writes: `apply` + `--from`

Many BOA forms submit **all** fields, so sending only the changed field can reset others. Merge the current values from the page's init endpoint first, then override:

```bash
wifi-cli apply net_lan.lan_save_ipv4 --from init_dhcpmain_page --set dhcpRangeEnd=192.168.1.200
# inspect output, then:
wifi-cli apply net_lan.lan_save_ipv4 --from init_dhcpmain_page --set dhcpRangeEnd=192.168.1.200 --apply
```

Other examples:

```bash
# add a port-forward rule (server-side name "app_nat"; action ids come from 'wifi-cli actions app_nat')
wifi-cli apply app_nat.virtual_server_add \
  --set cusSrvName=camera --set IpPrefixLen=32 --set wanStartPort=8080 --set wanEndPort=8080 \
  --set protoType=1 --set serverIp=192.168.1.50 --set lanPort=80

# diagnostics (non-mutating GET/POST reads; no backup needed for GET actions)
wifi-cli action diag_net.ping_test
wifi-cli apply diag_net.ping_test --set target_addr=1.1.1.1 --set waninf=1_TR069_INTERNET_R_VID_166 --apply

# dangerous actions are explicitly gated
wifi-cli apply mgmt_device.commit_reboot --apply --allow-destructive
```

Run `wifi-cli action <ref>` before applying anything: it shows field names, defaults, options, constraints, and detailed notes extracted from the live JS (including JS-computed fields and multi-step quirks).

### Curated helpers

```bash
wifi-cli wifi show [2g|5g] [--show-secrets]
wifi-cli wifi list-ssids 2g
wifi-cli wifi set 2g --ssid NAME --channel 6 --hidden 0 --disabled 0 --bandwidth 2 --txpower 0 --wmm 1 [--apply]
wifi-cli wifi security 2g --ssid NAME --psk 'passphrase' [--security-method 6] [--apply]
wifi-cli lan
```

`wifi set` merges the current `wlanPageInit_2G/5G` payload before posting `formWlanSetup`; `wifi security` merges the selected SSID entry from `initWlWpa_data_2G/5G` before posting `formWlEncrypt`. Both are dry-run unless `--apply`, and back up before applying.

### Config restore

`wifi-cli config restore FILE --apply --allow-destructive` uploads via multipart `formMgmConfigUpload` (with `csrfMask`) after auto-backup. This is **untested on live** (deliberately, to avoid touching router state); use the router's own UI for restores if unsure. `formMgmConfigUpload` expects `binary`; plaintext XML is XOR-obfuscated with key `tecomtec` before sending (the router's firmware also contains the `tecomtec` XOR routines). Firmware upgrade (`mgmt_device.firmware_upload`, file `.tar`) is catalogued but likewise untested.

---

## Command reference

| Command | What it does |
|---|---|
| `auth status|login|set-cookie|logout|clear` | Session management |
| `status`, `info`, `wan`, `pon`, `clients`, `lan`, `wifi show` | Curated read-only views |
| `get ENDPOINT [--param k=v]` | GET any `/boaform/getASPdata/<endpoint>` or full path; parsed output, `--json`, `--raw` |
| `pages`, `actions [page]`, `action REF`, `page PAGE` | Browse the reverse-engineered catalog; `page` fetches and parses all read endpoints of a control page |
| `apply REF [--set k=v ...] [--file field=path] [--from ENDPOINT ...] [--apply] [--allow-destructive] [--no-backup]` | Dry-run/apply any catalogued form action |
| `backup [--out FILE]`, `config show [--file FILE] [--filter TEXT] [--redact]`, `config restore FILE` | Config export / inspection / restore |
| `wifi show|set|security|list-ssids`, `lan` | Curated read/write helpers |

Global flags: `--host HOST`, `--timeout SECONDS`, `--json`, `--raw`. Exit codes: 0 ok, 2 auth required, 1 error.

---

## Reverse engineering notes

- **Sources:** portal HTML/JS captured from a live device, read-only endpoint samples, an exported config snapshot (local working captures, not included in this repo), and a matching public firmware web tree (`hg322g_251217` / `vd5v2802gw31_260204`, identical `js/controls/*`). No router config was changed during reverse engineering; only GETs, config exports, and user-driven browser logins were used. Personal/session data from the test device has been stripped from the specs and docs.
- **Protocol findings** are in `specs/auth_protocol.md`: login fields/tokens, IP-bound sessions + optional `sessionid` cookie, CSRF `FMask`, headerless HTTP/0.9 config export, HTTP response conventions, JS 295 s auto-logout timer, multipart uploads.
- **Per-control specs** were produced by 10 parallel read-only subagents into `specs/*.json` (schema in `specs/SCHEMA.md`), then merged by `scripts/build_catalog.py` into `src/wifi_cli/catalog.json` and `docs/CONTROLS.md`:
  - `status.json`, `network_wan_lan.json`, `network_wifi.json`, `network_misc.json`, `network_qos_route.json`, `security.json`, `applications.json`, `management_device.json`, `diagnostics.json`
- **Existing prior art check:** the closest public tool is the gist `ak4zh/39521c8a65383c9028a737e7570d0225` (`DG-GR6011_GPON_CLI.py`, a 2.8k-line BOA GPON manager; mirrored by ankurpandeyvns) plus `primalkz/ungated` (Syrotech SY-GPON-2010-WADONT web control panel). They target sibling Realtek/V-SOL BOA routers but use different endpoints/field names (e.g. `formWlanSetup_24g`/`wlan_init_24g` vs this firmware's `formWlanSetup`/`wlanPageInit_2G`, different form fields). No existing tool matched this exact `V3.0.00-240926` UI, so this CLI is built from the live JS; the gist's useful tricks (raw-socket export for headerless responses, `tecomtec` XOR key fallback) are reimplemented cleanly.
- **Live validation (read-only):** all 41 catalog pages fetched from the router with zero HTTP errors (some endpoints legitimately return empty because the feature is disabled on this unit, e.g. `getMqttConfig`, `asp_voip_e8c_get`, `getWlanCliDetailInfo`, `getAllCliInfo`, `getSystem log`, etc. — see `custom_page` flags `CF_WEB_CATVAGC=0`, `CF_WEB_BANDSTEERING_EN=0`, `page_attr` bits). `status`, `info`, `wan`, `pon`, `clients`, `lan`, `wifi show`, `backup`, `config show`, dry-run `wifi set/security` and dry-run `apply --from` were verified against the live router. No router-configuration mutating POST was sent.

### Layout

```
bin/wifi-cli              launcher (no dependencies)
src/wifi_cli/
  client.py               HTTP/1.0 + raw-socket BOA client, CSRF, auth detection, config export
  session.py              ~/.local/state/wifi-cli/session.json (mode 600)
  parse.py                ASP key=value / indexed / nested / JSON parsers, config XML + tecomtec XOR
  catalog.py              catalog loader / action resolver
  ops.py                  page fetch, action dry-run/apply, safety backup, --from merge
  curated.py              wifi show/set/security, lan show
  cli.py                  argparse CLI
  catalog.json            41 pages / 143 actions / 137 read endpoints (generated)
  lang_en.json            1009 UI label keys → English (extracted from LANG_new_en.js)
specs/                    per-group reverse-engineering specs + auth_protocol.md + SCHEMA.md
scripts/build_catalog.py  merges specs/*.json → catalog.json + docs/CONTROLS.md
skill/SKILL.md            agent skill (also installed in ~/.config/opencode/skills/wifi-router/)
docs/CONTROLS.md          human-readable catalog
tests/                    unittest suite (parse, client mock router, catalog, curated)
backups/                  optional project-local backups (gitignored)
```

### Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The mock-router tests cover auth detection, login error tokens/cookies, CSRF injection + retry, headerless config export, action dry-run/apply with `--from` merge, and destructive gating. Tests use a temporary state dir so they never touch the real session file.

---

## Known limitations

- Some pages have client-only UI actions (navigation/toggles/CSV export) that are not server endpoints and are intentionally absent from the catalog.
- Dynamic form fields (e.g. per-row marker inputs on delete actions like `app_nat.virtual_server_delete`, `sec_port.ip_port_filter_rule_delete_*`, `net_tr069.tr069_acl_delete`) are described in `wifi-cli action <ref>` notes and can be passed with `--set '<dynamicKey>=1'` (the action is marked `allow_extra_fields`).
- The live unit has 5G/CATV/BandSteering/VoIP features disabled/empty (`custom_page` flags), so those read endpoints return empty strings; their controls exist in the catalog and work on firmware where enabled.
- Config restore and firmware upload are implemented/catalogued but not executed live (safety).
