# Auth, Session, CSRF & HTTP Protocol (HG323RGW, live firmware V3.0.00-240926)
Local evidence: `login.html`, `js/Login_control.js`, `js/varify_code.js`, `js/index_control.js`, `js/language_support.js`,
`js/Auto_Page_generate.js` (fw tree), `js/sb-admin-2.min.js`, `bin/boa` + `lib/libmib.so` strings, `curl_verbose.txt`,
`export_raw.out`, `live/custom_page.txt`, `live/`, `status-samples/`, local probes `probe_out1.txt`/`probe_auth*.py`.
**No router HTTP calls were made.**
## 1. Login
- Page: `GET /login.html` (unauthenticated, 200, 3165 bytes in `login.html`).
- Form in `login.html`: `<form action=/boaform/admin/formLogin method=POST name="cmlogin" id="login_form">`.
- Fields (only these two are named/serialized):
  - `username` (text, id `login_username`)
  - `password` (password, id `login_password`)
- **No `csrfMask` on login.** `FMask_init()` explicitly returns early for `form#login_form`
  (`if ($(this).prop("id") == "login_form") return;`). Boa strings also list `formLogin` first among
  the special-cased form names before `csrfMask`/`CSRF TOKEN ERROR`.
- **Captcha is client-side only and is NOT posted.** `#text` is outside the `<form>` and has no `name`;
  `varify_code.js` generates 4 chars on canvas and `Login_control.js` checks `sublim()` before
  `$("#login_form").submit()`. Live `custom_page.txt`: `CF_WEB_CAPTCHA=1`, `CF_WEB_CAPTCHA_SIMPLE=0`.
  (Boa contains a legacy `ERROR: bad verifiction code!` string, but the shipped form sends no captcha param.)
- Old CVE scripts using `psd=` are for other firmware; this live form uses `password`.

```http
POST /boaform/admin/formLogin HTTP/1.0
Host: 192.168.1.1
User-Agent: wifi-cli/1.0
Content-Type: application/x-www-form-urlencoded
Content-Length: 27

username=admin&password=secret
```
### Login response tokens (`Login_control.js`, substring tests, HTTP 200 normally)

| Body token (substring) | Meaning / client action |
|---|---|
| `PW_OR_NAME_FALSE` | Wrong username or password ("wrong user name or password") |
| `LOGINED_ERROR_3=<seconds>` | 3 failed attempts; JS splits on `=`, `parseInt(data[1])`, counts down and disables login button. Boa fmt: `LOGINED_ERROR_3=%ld` (message says wait ~1 min) |
| `ANOTHER_USER_LOGINED` | Same account logged in elsewhere (only one session allowed) |
| `ANOTHER_SUSER_LOGINED` | Super-user already logged in (in Boa strings; **login JS does NOT handle it**, falls through to success!) |
| `YOU_HAVE_LOGINED` | Already logged in; JS waits 1.5 s then sends browser to `/` |
| `ADMINISTRATOR_ONLY` | Shown as "wrong user name or password" |
| `DEFAULT_ERROR` | Web authentication/system error (LANG_LOGIN_ERROR_6) |
| `DEFAULT_PASSWD` | Default password still active; JS redirects to `FT_Login.html` |
| anything else | Treated as success; JS redirects to `/`. Boa strings include `OK: login successfully!`; generic form success token is `success`. |

Boa also has error reason strings: Invalid username, Incorrect password, Exceeded login attempt limit,
Another user already logged in, User already logged in, Default password, System error, Other error
(`Login failed: username=%s, IP=%s, interface=%s, time=%s, reason=%s %s(code=%d)`, `Login successful: ... privilege=%d`).
CLI should require a `Set-Cookie: sessionid=...` and reject any known error token; do not assume the exact success body.
### Session cookie (`Set-Cookie` in Boa strings)
- Formats: `Set-Cookie: sessionid=%s; Path=/;`, `sessionid=%lld; Path=/;` (numeric id variant),
  `sessionid=%s; Path=/; secure; HttpOnly;`. No `Expires`/`Max-Age` (session cookie). Header may be
  emitted as `Set-cookie:` in CGI paths -> parse case-insensitively.
- Send as `Cookie: sessionid=<value>` on every authenticated request (pages, getASPdata GETs, POSTs, downloads).
  Live config has `WEB_BOA_ENABLE_HTTPS=0`; if HTTPS is enabled expect `secure; HttpOnly` (JS `document.cookie` cannot read it).
- Boa tracks login state in a login list supporting sessionid and IP entries (`get_sessionid_from_cookie`,
  `free_from_login_list_by_sessionid`, `free_from_login_list_by_ip_addr`, `[USER LOGIN SessionID]`, `[USER LOGIN IP]`,
  `MAX_ADMIN_NUM`, `SESSION_ID_ENABLE`/`CF_SESSION_ID_ENABLE`). `probe_out1.txt`: 192.168.1.8 was already
  authenticated without sending a cookie (GET `/` 200 index.html; GET formLogin -> `YOU_HAVE_LOGINED`),
  while 192.168.1.4 got 302 to `/login.html` and `PW_OR_NAME_FALSE`. Always store/use the cookie; single session only.
### DEFAULT_PASSWD / first login
Live export has `FORCE_CHANGE_PASSWORD=1`. `DEFAULT_PASSWD` redirects to `FT_Login.html`, whose JS posts
`/boaform/getASPdata/new_formPasswordSetup` (form id `management_user_form`, method POST, fields
`oldPasswd`, `newPasswd`, `affirmPasswd`; 6-16 chars, `sji_checkLoginPsk`; csrfMask injected by `FMask_init`).
Response success marker checked by JS is `Successs` (triple s), then it redirects to `login.html`. Then log in again.
## 2. Logout
- Hidden form in `index.html`/`index_u.html`/`index_s.html`:
  `<form action="/boaform/admin/formLogout" name="top" target="_top" id="Logout_form" method="POST" style="display:none">`.
- `FMask_init()` injects hidden `csrfMask` into `#Logout_form` (it is not `#login_form`); submit via ajaxForm
  (`sb-admin-2.min.js`: `if (data != "false") window.location = "login.html"; else alert("Logout Error!");`).
- Request: `POST /boaform/admin/formLogout` urlencoded `csrfMask=<FMask>` + `Cookie: sessionid=<id>`.
  Response `false` = error; any other body (`success`, `OK: logout successfully!`, etc.) = success -> clear local cookie.
## 3. CSRF / FMask
- Endpoint: `GET /boaform/getASPdata/FMask` -> 32-byte token (ASCII, hex-like; `probe_out1.txt`: len=32,
  sha prefix `c39cbcad11e6` for two immediate GETs from both interfaces, **no Set-Cookie**; headers:
  `X-XSS-Protection: 1;mode=block`, `X-Frame-Options: SAMEORIGIN`, `Connection: close`, `Cache-Control: no-cache`,
  `Content-Type: text/html`). It is served even pre-auth (200, 32 bytes), but fetch it fresh after login.
- **Field name:** `csrfMask`. In `language_support.js` `FMask_init()`:
  `var csrf = OneForAll("getASPdata/FMask",5,0,0,0); last_request_time = Date.now();` then for every `form`
  except `#login_form`: update existing `input[name='csrfMask']` or append `<input type='hidden' name='csrfMask' value="...">`.
- Refresh triggers in browser: `setTimeout(FMask_init, 1000)` on every page that loads `language_support.js`
  (including login/FT_Login), after `load_js_page()` navigations, after every `ajaxForm_init()` response
  (`Auto_Page_generate.js`), on dialog creation (`APG.new_flow`), explicitly in some control files, and in
  `Keep_Page_alive` on body click if `now_timestamp - last_request_time > 230000`.
- Token is opaque/session- and time-scoped (`newweb_csrf_Mask`, `get_csrf_hash` in Boa). Don't hardcode or cache long;
  re-fetch `FMask` before mutations (and after an idle gap). Missing/wrong/stale token yields body `CSRF TOKEN ERROR`
  (Boa strings), usually HTTP 200, not `success`.
- Required on which POSTs: **every POST form except login** (all `/boaform/getASPdata/form*` mutations,
  `/boaform/admin/formLogout`, `formMgmConfig`, `formMgmDfConfigUpload`, etc.). GETs (`getASPdata/*`, downloads) do not take csrfMask.
- Multipart uploads: JS `FMask_init` adds hidden `csrfMask` to upload forms too (`formMgmConfigUpload`,
  `formMgmDfConfigUpload`, `formUpload`, `formTR069CACert`). jQuery.form serializes it via FormData/iframe as a regular
  multipart text part `name="csrfMask"` alongside the file part `name="binary"` (Boa has `getcgiparam_multipart`).
  Boa strings list `formLogin`, `formUpload`, `formMgmConfigUpload`, `formTR069CACert` immediately before `csrfMask`/
  `CSRF TOKEN ERROR`, suggesting those may be special-cased/exempt server-side; still include `csrfMask` in every
  multipart POST to match browser behavior and for `formMgmDfConfigUpload`.
## 4. Config export (`formMgmConfig`) & encryption
- Form in `Management_Device_control.js`: `["form","download_config_file_form","action=\"/boaform/getASPdata/formMgmConfig\" method=\"post\"","1", , download_config_file_action]`
  with no input fields; only hidden `csrfMask` is injected. `curl_verbose.txt` shows POST with
  `Content-Length: 41` = `csrfMask=` (9 bytes) + 32-byte token.
- **Why curl errors "Received HTTP/0.9 when not allowed":** Boa's `formMgmConfig` handler writes the raw XML body
  with **no HTTP status line or headers** (curl 8.x rejects headerless responses unless `--http0.9`; `export_headers.txt` is 0 bytes;
  `curl_verbose.txt` first received line is `<Config_Information_File_8671>`). Browser ajaxForm tolerates it as XHR text.
- Raw-socket recipe (verified in `curl_verbose.txt`, `export_raw.out`, local gist/client):
  send HTTP/1.0 request, read until EOF, if payload starts with `HTTP/` strip headers, else treat entire payload as body:
```http
POST /boaform/getASPdata/formMgmConfig HTTP/1.0
Host: 192.168.1.1
Cookie: sessionid=<id>
User-Agent: wifi-cli/1.0
Accept: */*
Content-Type: application/x-www-form-urlencoded; charset=UTF-8
X-Requested-With: XMLHttpRequest
Content-Length: 41
Connection: close

csrfMask=<32-char token>
```
- Response format: plaintext XML, **no headers/Content-Length**, `export_raw.out` = 114487 bytes starting
  `<Config_Information_File_8671>\n<Value Name="WAN_MODE" Value="7"/>\n...` ending `</Config_Information_File_8671>\n`,
  with `<Value Name="KEY" Value="..."/>` lines and `<chain chainName="...">` blocks. **Contains secrets in plaintext**
  (account/TR-069/telnet passwords) — save with 0600 perms, redact in output. JS names downloaded file `lastgood.xml`
  (`download_config_file_action -> XMLDownload -> _file_download(data,"lastgood","xml")`; because response != `success`,
  it is handled by ajaxForm fail callback path in `ajaxForm_init`).
- Plaintext vs XOR: live `formMgmConfig` export is **plaintext XML** (do not XOR-decrypt blindly; if first non-space byte
  is `<`, use as-is). Firmware config crypto exists: `libmib.so` exports `xor_encrypt`, `xor_encrypt2`,
  `check_xor_encrypt`, `XOR_KEY` object at 0xef0d4 = `"tecomtec"`, plus `CONFIG_XMLENC`, `CONFIG_HEADER`,
  `CONFIG_TRAILER`; `loadconfig`/`saveconfig` import `check_xor_encrypt`; `boa` contains key string
  `20src*xml*xor25` near `save_cs`/restore code and `/tmp/enc_xml_tmp`. Local reference gist implements repeated-key
  XOR with `b"tecomtec"` for config backup encrypt/decrypt. So fallback: if payload is not `<` XML, try repeating-key
  XOR `tecomtec` and check for `<Config_Information_File_8671>`.
- Import/upload actions (destructive): form `Upload_Config_file_form` (`name='ConfigF'`, `enctype="multipart/form-data"`),
  file input `#upgrade_file name="binary"` (client checks extension `.xml`); `#Upload_Config_file_submit` posts
  `/boaform/getASPdata/formMgmConfigUpload`, `#Upload_Config_file_toDefault_submit` switches action to
  `/boaform/getASPdata/formMgmDfConfigUpload` ("save current as customer default"). Response success token `success`;
  failure snippets `SAVE_FAILED`/`UPLOAD_FAILED`/`Restore settings ... failed`. Upload may be plaintext or XOR-`tecomtec`
  encrypted (`check_xor_encrypt`); include multipart `csrfMask`. Firmware upgrade form `Upload_File_form` (form `name="password"`,
  field `binary`, action `/boaform/getASPdata/formUpload`, checks `.tar`) is likewise destructive; response tokens include
  `INVALID_FILE`, `FILE_TOO_LARGE`, `INCORRECT_FORMAT`, `MODEL_IMAGE_FILE_ERROR`, `VENDOR_IMAGE_FILE_ERROR`,
  `PONLOCK_IMAGE_FILE_ERROR`, `DEFAULT_IMAGE_FILE_ERROR`, `UPGRADE_FLASH_START <secs>`.
## 5. Binary downloads & HTTP quirks
- `get_bin_file(url, filename)` (`language_support.js`): XHR `GET` with `responseType="blob"`, expects HTTP 200, saves via
  FileReader data URL. GET endpoints (need session cookie, no csrfMask):
  `/boaform/getASPdata/tcpdump_download` -> `<ifIndex>_capture.tar` (only when tcpdump status=2),
  `/boaform/getASPdata/wlan_cap_download` -> `wlan.cap`, `/boaform/getASPdata/diag_log_download` -> `diag_log.tar`,
  `/boaform/getASPdata/serial_log_download` -> `serial_log.txt`, `/boaform/getASPdata/getIperfRecord` -> `iperf_record.txt`,
  `/boaform/getASPdata/get_user_log` -> text/User_Log.txt. Syslog download is not a GET: POST `/boaform/getASPdata/formSysLog`
  with `action=saveLog` (+csrfMask), response text saved client-side as `syslogd.txt`. Boa also serves `omcilog.tar`
  with `Content-Disposition: attachment;filename="omcilog.tar"`.
- Quirks: Boa static/dynamic responses are `HTTP/1.0` (`HTTP/1.0 200 OK`, `HTTP/1.0 302 Moved Temporarily`); static files include
  `Content-Length`+`Last-Modified` (e.g. index.html 4477, login.html 3165), but dynamic `getASPdata`/login/FMask responses
  omit `Content-Length` and add `Cache-Control: no-cache`, relying on `Connection: close` EOF. Boa strings include
  `HTTP/1.0 200 OK`, `Content-Type: application/octet-stream;`, `Content-Disposition: attachment;filename="%s"` for
  config/log saves, but `formMgmConfig` itself returns headerless HTTP/0.9. CLI download helper should tolerate both:
  read until EOF, parse headers only if `HTTP/` prefix present, never require `Content-Length`.
## 6. Response conventions
- Unauthenticated protected page (`probe_out1.txt`): `HTTP/1.0 302 Moved Temporarily` with `Location: /login.html`
  (body 119 bytes HTML, `X-Frame-Options: SAMEORIGIN`, `Connection: close`, `Content-Type: text/html`).
  Pre-auth allowlist in Boa strings includes `/login.html`, `/%s/login.html`, `/FT_Login.html`, login assets,
  `/boaform/getASPdata/custom_page`, `/boaform/getASPdata/FMask`, `new_formPasswordSetup`, quick-guide/form init endpoints.
  Dynamic endpoints may instead return 200 HTML login page; global_control `get_js` reloads if a JS response Content-Type
  is not javascript. CLI auth detector: 301/302 Location containing `login`, or body containing `action=/boaform/admin/formLogin`
  / `id="login_form"`.
- Form success: exact body `success` (checked by `Auto_Page_generate.js ajaxForm_init` -> hides spinner, success callback,
  `MyAlert(LANG_SUBMIT_SUCCESS)`, then `FMask_init()`). Non-`success`: call fail callback, show `L(data)` if `data` is a
  lang key (e.g. `LANG_...`), else log raw. Some pages use custom callbacks/strings (`nolist`, HTML fragments, XML, key=value).
  Business errors still typically use HTTP 200 with a token/body; always inspect body, not only status.
- Logout returns `false` on error (JS: anything else = success). CSRF failure body: `CSRF TOKEN ERROR`.
  Boa has `Reject the GET request!` for form handlers that require POST — use POST for all form targets.
- Helper `OneForAll(target, mode, Op, selector, time)` (`language_support.js`): ignores extra args, sets
  `$.ajaxSetup({async:false})`, `$.get("/boaform/" + target, ...)`, returns raw response text; `getASPdata(name)` =
  `OneForAll("getASPdata/" + name, 5,0,0,0)`. It ignores HTTP status and returns `""` on failure; CLI should surface 302/login HTML.
  getASPdata content-type is `text/html` even for key=value/ampersand data (probe_out1 headers).
## 7. Timeouts / auto-logout
- `language_support.js` global JS timers (on every page loading it):
  - `FMask_init()` sets `last_request_time = Date.now()` every time it runs (page load +1 s, page switch, dialog open,
    after every ajaxForm, click after idle >230 s).
  - `Keep_Page_alive()` (starts +3 s): on `body` click, if `now_timestamp - last_request_time > 230000` (230 s) calls `FMask_init()`
    (also refreshes token/keepalive). No periodic heartbeat; only click-triggered.
  - `Page_Time_Remain()` (starts +2 s, every 1 s): if `now_timestamp - last_request_time >= 295000` (295 s = 4m55s),
    executes `$("#Logout_button").click()` -> submits `#Logout_form` POST `/boaform/admin/formLogout` (async false).
    On login/FT pages `#Logout_button` does not exist so the click is a no-op.
- So browser auto-logs out ~295 s after last form/page load if user does not click; clicking after 230 s refreshes FMask and resets.
- Server side: `poll_autoLogout` handler and strings `web login user's idle time is over %d min, logout`,
  `[timeout] free from session id !!!`, `SESSION_ID_ENABLE`/`CF_SESSION_ID_ENABLE`, `MAX_ADMIN_NUM` exist. Live export has no
  explicit web-timeout key (LANG_WEBTIMEOUT label exists but no CF_WEB_TIMEOUT value). Assume session can expire in minutes.
## 8. CLI pitfalls / recommendations
- Use HTTP/1.0 + `Connection: close` and raw socket fallback for headerless/HTTP-0.9 responses; never rely on
  `Content-Length` or keep-alive. Bypass proxy env for 192.168.1.1.
- Send browser-like headers: `Host`, `User-Agent`, `Accept: */*`, `Cookie: sessionid=...`, `Connection: close`; on POST add
  `Content-Type`, `Content-Length`, `X-Requested-With: XMLHttpRequest`, `Referer: http://<host>/`, `Origin: http://<host>`.
  Boa parses `HTTP_REFERER`/`HTTP_USER_AGENT` (CGI env); local captures show no hard Referer gate (curl_verbose POST
  `formMgmConfig` had no Referer and reached handler; probe_auth used custom UA/no Referer), so parity headers are defensive.
- Never send `csrfMask` on login; do not post captcha. Login POST only `username` + `password`; check `Set-Cookie` and all
  tokens including `ANOTHER_SUSER_LOGINED` and `LOGINED_ERROR_3=N`.
- Fetch fresh `FMask` after login and before writes; inject as `csrfMask` in urlencoded body and multipart body part; if response
  is `CSRF TOKEN ERROR` refresh token and retry once, don't loop. Do not put csrfMask on GET/download URLs.
- Single-session router: `YOU_HAVE_LOGINED`/`ANOTHER_USER_LOGINED`/`ANOTHER_SUSER_LOGINED` mean conflicts; stale sessions may
  persist until timeout/kick. Reuse saved sessionid; logout clears router session + delete local session file.
- Handle 302 `Location: /login.html` and 200 login HTML as auth expiry; don't parse as data. Parse headers case-insensitively
  (`Set-Cookie`/`Set-cookie`, `Location`/`location`). Cookie may become numeric (`%lld`) or `secure; HttpOnly`.
- `formMgmConfig` export and config XML contain plaintext credentials; never echo cookie/passwords, save backups 0600, redact.
