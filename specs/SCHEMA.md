# Control Spec Schema (wifi-cli reverse engineering)

Analyze live router control JS files from:
  portal-capture/js/controls/
Reference (identical full web tree, includes helper JS, CSS, HTML):
  firmware-tree/more/vd5v2802gw31_260204/fs/home/httpd/web/
Live sample responses (already captured read-only):
  live-samples/ , status-samples/
Exported config snapshot (read-only reference):
  portal-capture/export_raw.out
Language labels (JS keys -> English):
  portal-capture/js/LANG_new_en.js

NEVER send any HTTP request to 192.168.1.1. Analysis is 100% local files. Do not modify the router.

Write ONE JSON file per assigned group to: `specs/<file>.json`
Validate it parses as JSON before finishing (python3 -m json.tool).

Required top-level shape:
{
  "group": "<group name>",
  "pages": [
    {
      "id": "<sidebar id if known, e.g. net_lan>",
      "access": ["admin"] or ["admin","user"] etc. (from Sidebar_init.js Admin_Sidebar/User_Sidebar),
      "control_file": "Network_LAN_control.js",
      "title": "LAN",
      "init_requests": [
        {
          "path": "boaform/getASPdata/... (full path after host, no leading slash)",
          "method": "GET" or "POST",
          "form": {"field": "value"} or null,
          "query": "raw query if built dynamically" or null,
          "returns": "keyvalue_lines (key=value per \n) | amp_keyvalue (a=b&c=d) | json | html | text | binary | empty",
          "notes": "when it is called, what data it returns, sample response file if in capture-files/live"
        }
      ],
      "actions": [
        {
          "id": "short_unique_action_id",
          "title": "human readable label",
          "action": "boaform/... post target, full path after host",
          "method": "POST",
          "enctype": "urlencoded" (default) | "multipart",
          "fields": [
            {
              "name": "http form field name",
              "label": "English label derived from lang key if possible",
              "type": "hidden|text|password|number|select|radio|checkbox|file|textarea|button",
              "default": "initial value if hardcoded",
              "options": [{"value":"0","label":"Disabled"}],
              "required": true/false,
              "constraints": "e.g. integer 1-4094, 8-63 chars, IPv4, MAC",
              "notes": "how the JS fills it (hidden set by JS, derived from another field, etc.)"
            }
          ],
          "needs_csrfMask": true,
          "destructive": false,
          "notes": "response semantics (success token / redirect / reload), confirmation dialogs, multi-step flow, programmatic triggers, GETs that must precede it"
        }
      ],
      "notes": "page-level quirks, dynamic endpoints, JS-computed fields, buttons that just call GET endpoints, etc."
    }
  ]
}

Guidelines:
- Be exhaustive: every form action, every submit button, every add/delete/edit/refresh action, every GET/XHR/OneForAll/getASPdata used, every form field including hidden fields and JS-computed values (e.g. base64 encode64/decode64, selected wan index, derived passwords, action=add/del/sv flags).
- Form definitions in the new-UI JS are generated via arrays like ["form", "form_id", "action=\"/boaform/...\" method=\"post\"", "1", success_cb, fail_cb] and field rows ["hidden","name","value"], ["text","id","label","name","maxlength"], ["select","id","label","name", [[val,label],...], ...], ["file",...], ["submit","id",check_cb,label]. Read Auto_Page_generate.js Table_Build_init to understand row types precisely. Buttons may also be bound with $("#id").on("click", ...) that set hidden fields or call $.post/$.get directly: include those as actions or init_requests and explain.
- Distinguish read-only/GET endpoints from mutating POST actions. Mark destructive=true for reboot, factory reset, default-config, firmware upgrade, config upload, WAN/delete/reboot-like, port mirror, tcpdump/capture, log clear, etc. When unsure, mark destructive true.
- Record exact field names and URL paths as strings. Do not guess: if an endpoint or field name is computed dynamically, show the JS expression/pattern and explain.
- Include CSRF note: every POST form gets hidden csrfMask injected by FMask_init (except login form); set needs_csrfMask accordingly. File/multipart forms also may need csrfMask as a form field; check JS.
- Use English labels from LANG_new_en.js where identifiable.
- If files are huge, use python/grep to extract systematically, then verify against source.
- Keep JSON valid; no comments/trailing commas. You may also print a short summary in your final response (<= 30 lines) listing page ids, action count, and any surprises.
