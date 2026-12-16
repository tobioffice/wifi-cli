---
name: wifi-router
description: Control and inspect the Netlink/V-SOL HG323RGW router at 192.168.1.1 with the wifi-cli tool. Use when the user asks to check router/WAN/PON status, list connected devices, view or change Wi-Fi/LAN/firewall/port-forwarding/router settings, back up or restore router config, run router diagnostics, or log in to the router portal and capture browser auth.
---

# WiFi Router CLI (Netlink/V-SOL HG323RGW @ 192.168.1.1)

`wifi-cli` (installed at `~/.local/bin/wifi-cli`; source in this project checkout) wraps the router's own BOA form API, reverse-engineered from the live web UI (41 control pages, 143 actions, 137 read endpoints in the catalog). Reads are read-only. Writes are dry-run by default, auto-export a config backup first, and destructive actions need an extra flag.

## 1. Check auth first

```bash
wifi-cli auth status --json
```

- `authenticated: true` → ready. On this firmware auth is usually a **source-IP session** ("source-IP session; no sessionid cookie issued"): after a browser login on this same machine, CLI requests from this machine just work. Some builds issue a `sessionid` cookie; the CLI uses it automatically if saved.
- `authenticated: false` → do the browser login below.

### Browser login + auth capture

1. Open the portal in the user's visible in-app browser:
   ```
   const tab = await tools.browser.tabs.open({ url: "http://192.168.1.1/" })
   ```
2. Ask the user to log in in that tab: "I opened the router login page in the browser beside this chat — please log in there (username, password, and the captcha shown on the page)."
3. Wait for them to finish: poll `tools.browser.evaluate({ tabID: tab.id, script: "location.pathname + ' ' + document.title" })` (or `tools.browser.wait`) until the tab leaves `/login.html` and shows the dashboard (`/` or `/index.html`).
4. **Close the browser tab promptly** (do not click Logout):
   ```
   await tools.browser.tabs.close({ tabID: tab.id })
   ```
   Reason: the logged-in page runs a JS timer that auto-submits Logout ~295 seconds after its last page load. Closing the tab stops that timer while keeping the server-side session for the CLI.
5. Run `wifi-cli auth status --json` (same machine). If `authenticated: true`, you're done — no cookie capture is needed for source-IP sessions.
6. **Cookie-build fallback** (only if step 5 still says not authenticated): capture the `sessionid` cookie from the login POST before closing the tab:
   - `tools.browser.network.list({ tabID, urlContains: "formLogin" })` → find the POST request → `tools.browser.network.get({ tabID, id })` → scan `responseHeaders` for a `set-cookie` with `sessionid=`.
   - Or `tools.browser.evaluate({ tabID, script: "document.cookie" })` (if not HttpOnly).
   - Or ask the user for the cookie value from DevTools → Application → Cookies → http://192.168.1.1.
   - Save without echoing the secret:
     ```bash
     printf '%s' 'sessionid=<value>' | wifi-cli auth set-cookie
     ```
   - Last resort: `wifi-cli auth login -u <username>` (prompts password hidden; captcha is client-side only). If it replies `DEFAULT_PASSWD`, the user must complete the forced password change on the browser FT_Login page, then use steps 1–4.
7. Verify with `wifi-cli auth status --json`. Never print cookie values in chat.

Sessions expire (server idle timeout and/or the page's 5-minute logout timer). If any command exits with code 2 / "auth required", repeat this login flow. Only one admin session is allowed at a time (`ANOTHER_USER_LOGINED`).

## 2. Read-only commands

```bash
wifi-cli status                 # dashboard: device, WAN, PON, DHCP, wifi, CATV
wifi-cli info                   # device model/version/serial/resources/flags
wifi-cli wan                    # WAN IPv4/IPv6 + PPPoE status
wifi-cli pon                    # PON state, optical tx/rx power, temperature
wifi-cli clients                # DHCP leases + live wireless clients (add --json to script)
wifi-cli get E8BPktStatsList    # wired LAN port state (Up/Down, speed, counters)
wifi-cli lan                    # LAN IPv4/DHCP, reservations, IPv6, RA
wifi-cli wifi show [2g|5g]      # WiFi basic/security/advanced/WPS + live status (PSK redacted)
wifi-cli get <endpoint>         # GET any /boaform/getASPdata/<endpoint> (e.g. dev_basic_info)
wifi-cli backup                 # export config XML to ~/.local/state/wifi-cli/backups/ (mode 600)
wifi-cli config show --redact --filter WLAN   # inspect exported/live config values
```

Add `--json` to any command for machine-readable output.

## 3. All controls: catalog, page reads, guarded writes

```bash
wifi-cli pages                          # all 41 control pages with read/action counts
wifi-cli actions                        # all actions; destructive ones flagged YES
wifi-cli actions net_lan                # actions for one page
wifi-cli action net_lan.lan_save_ipv4   # fields, types, defaults, options, constraints, notes
wifi-cli page net_lan                   # fetch + parse every read endpoint of a page
wifi-cli page net_2g --json             # same, JSON
wifi-cli get initWlWpa_data_2G          # raw GET any endpoint
```

### Writes: preview first, then `--apply` (auto-backup, CSRF handled)

`wifi-cli apply` is a **dry run** unless `--apply` is passed. With `--apply`, for POST actions it: (1) refuses actions marked destructive unless `--allow-destructive`; (2) exports a config backup (`pre-action-*.xml`) and aborts if that fails; (3) fetches a fresh CSRF `FMask` and adds `csrfMask`; (4) posts the form and prints the router's response (`success` = accepted). GET actions (logs/diagnostics downloads) are read-only and skip backup/CSRF. `wifi set`/`wifi security --apply` back up as `pre-wifi-*.xml` / `pre-wifi-security-*.xml`.

Some delete actions use dynamic per-row marker fields (e.g. `<filterName>_flag`, `<rmlKey>`). Their `wifi-cli action` notes explain the field name; pass it with `--set '<dynamicKey>=1'` (such actions accept extra fields).

Many config forms submit **all fields** and will reset anything omitted. Merge the current values first with `--from <init-endpoint>`, then override just what should change:

```bash
# preview: change DHCP pool end while keeping every other LAN field current
wifi-cli apply net_lan.lan_save_ipv4 --from init_dhcpmain_page --set dhcpRangeEnd=192.168.1.200

# execute only after the user explicitly approves this change:
wifi-cli apply net_lan.lan_save_ipv4 --from init_dhcpmain_page --set dhcpRangeEnd=192.168.1.200 --apply

# destructive actions additionally need --allow-destructive (plus explicit user confirmation)
wifi-cli apply mgmt_device.restore_default_config --set reset=4 --apply --allow-destructive
```

Curated helpers (dry-run unless `--apply`; backup on apply; secrets masked):
```bash
wifi-cli wifi set 2g --ssid NewName --channel 6 --hidden 0
wifi-cli wifi security 2g --ssid <SSID> --psk <passphrase> [--security-method 6] --apply
```

**Safety rules (non-negotiable):**
- "Check / show / can you see" = read-only. Never send a mutating request unless the user asked for that specific change.
- Before ANY change ensure a backup exists (`wifi-cli backup`, or let `--apply` auto-backup) and tell the user the backup path.
- Never run reboot, factory reset, config restore/upload, firmware upload, or other destructive actions without explicit confirmation describing the effect.
- Don't print config XML / PSKs / cookies; use `--redact` or `wifi-cli wifi show` (masked by default).
- Note that changing LAN IP, WAN, or Wi-Fi/radio/MAC filtering can disconnect the session or drop other devices; warn the user before applying. MAC filtering only blocks new associations unless the radio is bounced.
- After any write, verify with the matching read command (`wifi-cli get ...` / `page`) and revert test rules (blacklists, bans, temp limits) when done.
- `wifi-cli config restore` is implemented but untested live; don't use it unless the user explicitly asks and understands the risk.

## 4. Error handling

- Exit code 2 / `auth required` → session missing/expired → repeat browser login flow.
- `DEFAULT_PASSWD` → forced password change: log in via browser FT_Login page, then check auth status.
- `ANOTHER_USER_LOGINED` / `ANOTHER_SUSER_LOGINED` → another admin session exists; wait or close it.
- `LOGINED_ERROR_3=N` → too many failed logins; wait N seconds.
- Connection errors → verify `ip route` / router reachability at 192.168.1.1 before anything else.
