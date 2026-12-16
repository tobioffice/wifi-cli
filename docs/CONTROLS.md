# Router control catalog

Generated from 41 control pages; 143 actions, 137 read endpoints (43 destructive).

## Pages

| Page id | Title | Access | Reads | Actions | Control JS |
|---|---|---|---|---|---|
| `app_voip` | VOIP Basic Settings | admin, user | 1 | 1 | Application_VOIP_control.js |
| `app_voipadv` | VOIP Advance Settings | admin | 1 | 1 | Application_VOIP_Adv_control.js |
| `app_igmp` | Multicast Setting | admin | 5 | 5 | Application_Multicast_Setting_control.js |
| `app_nat` | Advance NAT | admin, user | 2 | 4 | Application_Advanced_NAT_control.js (admin) / Application_Advanced_NAT_u_control.js (user) |
| `app_mqtt` | MQTT | admin, user | 1 | 1 | Application_MQTT_control.js |
| `app_other` | Others | admin, user | 7 | 13 | Application_Others_control.js |
| `diag_net` | Network Diagnostics | admin, user | 2 | 6 | Diagnose_Network_control.js |
| `diag_loop` | Loopback Test | admin | 2 | 1 | Diagnose_LoopBack_control.js |
| `port_mirror` | Port Mirror | admin, user | 3 | 2 | Diagnose_PortMirror_control.js |
| `diag_self` | Self-diagnosis | admin | 9 | 6 | Diagnose_Self_control.js |
| `diag_ap` | AP Detect | admin, user | 4 | 0 | Diagnose_AP_Detect_control.js |
| `diag_iperf` | Iperf Test | admin | 4 | 1 | Diagnose_Iperf_Test_control.js |
| `mgmt_device` | Device Manage (LANG_DEVICE_MANAGEMENT) | admin, subadmin, user | 1 | 11 | Management_Device_control.js |
| `mgmt_user` | User Manage (LANG_USER_MANAGEMENT) | admin, subadmin, user | 1 | 1 | Management_User_control.js |
| `mgmt_log` | Log Manage (LANG_LOG_FILE_MANAGEMENT) | admin, subadmin | 2 | 7 | Management_Log_File_control.js |
| `mgmt_other` | Other Manage (LANG_OTHER_MANAGEMENT) | admin, subadmin | 3 | 4 | Management_Other_control.js |
| `net_client` | Wifi Client | admin, user | 1 | 1 | Network_ClientMangement_control.js |
| `net_family_gourp` | Parental Control | admin, user | 4 | 7 | Network_FamilyGroupManagement_control.js |
| `net_catv` | CATV | admin | 2 | 2 | Network_CATV_control.js |
| `net_qos` | QoS | admin | 3 | 8 | Network_QoS_control.js |
| `net_route` | Route | admin | 4 | 7 | Network_Route_control.js |
| `net_time` | Time | admin, user | 3 | 1 | Network_Time_control.js |
| `net_tr069` | TR069 | admin, user | 3 | 8 | Network_TR069_control.js |
| `net_wan` | WAN | admin, user | 7 | 3 | Network_WAN_control.js |
| `net_lan` | LAN | admin, user | 4 | 5 | Network_LAN_control.js |
| `net_mtu` | MTU | admin | 1 | 1 | Network_MTU_control.js |
| `net_bind` | Binding | admin | 3 | 1 | Network_Binding_control.js |
| `net_dual` | Band Steering | admin, user | 1 | 1 | Network_BandSteering_control.js |
| `net_2g` | 2.4G | admin, user | 7 | 7 | Network_2.4G_control.js |
| `net_5g` | 5G | admin, user | 9 | 8 | Network_5G_control.js |
| `sec_fw` | Firewall | admin | 1 | 1 | Security_Firewall_control.js |
| `sec_mac` | MAC Filtering | admin, user | 2 | 3 | Security_MAC_Filter_control.js |
| `sec_url` | URL Filtering | admin, user | 2 | 3 | Security_WAN_Access_control.js |
| `sec_port` | IP/Port Filtering | admin | 3 | 5 | Security_Port_Filter_control.js |
| `sec_login` | Login Privilege | admin | 3 | 4 | Login_Privilege_control.js |
| `stat_index` | Device Info | admin, user | 4 | 2 | index_control.js |
| `stat_wan` | WAN Info | admin, user | 6 | 0 | Status_WAN_control.js |
| `stat_pon` | PON Info | admin, user | 2 | 0 | Status_PON_control.js |
| `stat_user` | User Info | admin, user | 9 | 1 | Status_Connected_User_control.js |
| `stat_catv` | CATV Status | admin | 2 | 0 | Status_CATV_control.js |
| `stat_wlan` | Wireless Performance | admin | 3 | 0 | Status_Wireless_Performance_control.js |

## `app_voip` — VOIP Basic Settings

Control JS: `Application_VOIP_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/asp_voip_e8c_get` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `voip_basic_save` | Save VOIP Basic Settings | `POST boaform/admin/voip_e8c_set` | no | servertype, register_addr, register_port, backupreg_addr, backupreg_port, proxy0_addr, proxy0_subscribe_enable, proxy0_port, +22 |

Notes: Sidebar entry app_voip in both Admin_Sidebar and User_Sidebar using Application_VOIP_control.js (Admin_Sidebar also serves subadmin/page_priv=2 with CF_WEB_SIDEBAR_BLACKLIST_SUBADMIN). Page has one card Basic_Config_row ('VOIP Basic Settings') and one form Basic_Config_form. Init GET asp_voip_e8c_get populates all fields; after_success refetches. No edit/delete/reboot actions. Password fields are posted in clear urlencoded form; no base64/obfuscation in JS.

## `app_voipadv` — VOIP Advance Settings

Control JS: `Application_VOIP_Adv_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/asp_voip_e8c_get` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `voip_adv_save` | Save VOIP Advance Settings | `POST boaform/admin/voip2_e8c_set` | no | sipPort, rtpPort, packetTime, dtmfMode, rfc2833_payload, echo_cancellation, useVad, useT38, +40 |

Notes: Sidebar app_voipadv only in Admin_Sidebar (Application_VOIP_Adv_control.js); Admin_Sidebar also used for subadmin with CF_WEB_SIDEBAR_BLACKLIST_SUBADMIN. Single card/form. after_success only refetches GET (does not restore textarea? Page sets textarea from GET on init; after success set_obj_data_to_html updates textarea because its textarea fallback branch writes val for textarea[name=dialplan]).

## `app_igmp` — Multicast Setting

Control JS: `Application_Multicast_Setting_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/igmproxyList` — keyvalue_lines
- `GET boaform/getASPdata/get_wan_name_list2` — keyvalue_lines
- `GET boaform/getASPdata/listWanName` — keyvalue_lines
- `GET boaform/getASPdata/get_IGMP_Status` — keyvalue_lines
- `GET boaform/getASPdata/get_MLD_Status` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `igmp_snooping_save` | Save IGMP Snooping Configuration | `POST boaform/getASPdata/formIgmpSnooping` | no | snoop |
| `igmp_proxy_save` | Save IGMP Proxy Configuration | `POST boaform/getASPdata/formIgmproxy` | no | daemon4, ext_if4 |
| `mld_snooping_save` | Save MLD Snooping | `POST boaform/getASPdata/formMLDSnooping` | no | MLD_snoop |
| `mld_proxy_save` | Save MLD Proxy Configuration | `POST boaform/getASPdata/formMLDProxy` | no | daemon, ext_if |
| `iptv_mcast_vlan_save` | Set Multicast VLAN for an IPTV/WAN interface (popup opened by clicking IPTV table row) | `POST boaform/getASPdata/formMcastVlanMapping` | no | WanName, if_index, mVlan |

Notes: Sidebar app_igmp only in Admin_Sidebar (Application_Multicast_Setting_control.js), title literal 'Multicast Setting'. Page has 3 Auto_Page_generate cards: IGMP_Page (IGMP Snooping + IGMP Proxy), MLD_Page (MLD Snooping + MLD Proxy), IPTV_Page (IPTV read-only table). IGMP/MLD interface GETs fire during script evaluation before ready; listWanName/get_IGMP_Status/get_MLD_Status in ready. Click handler on .container-fluid toggles ext_if4/ext_if visibility from daemon4/daemon values and hides IGMP_Proxy_row/MLD_Proxy_row when respective list response contained 'nolist'; invoked immediately via $('.container-fluid').click(). Rendered by Auto_Page_generate: submit buttons are type=button and call $(form).submit() via JS.

## `app_nat` — Advance NAT

Control JS: `Application_Advanced_NAT_control.js (admin) / Application_Advanced_NAT_u_control.js (user)` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/GetAlgTypes` — keyvalue_lines
- `GET boaform/getASPdata/virtualSvrList` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `alg_save` | Save ALG (Application Layer Gateway) switches (admin file only) | `POST boaform/getASPdata/formALGOnOff` | no | ftp_algonoff, tftp_algonoff, h323_algonoff, rtsp_algonoff, l2tp_algonoff, ipsec_algonoff, sip_algonoff, pptp_algonoff, +1 |
| `dmz_save` | Save DMZ Host configuration | `POST boaform/getASPdata/formDMZ` | no | dmzcap, ip |
| `virtual_server_delete` | Delete selected Virtual Server (port-forwarding) rules | `POST boaform/admin/formVrtsrv` | YES | action |
| `virtual_server_add` | Add Virtual Server (port-forwarding) rule (popup) | `POST boaform/admin/formVrtsrv` | no | cusSrvName, remotehost, IpPrefixLen, wanStartPort, wanEndPort, protoType, serverIp, lanPort, +2 |

Notes: Sidebar id app_nat appears in Admin_Sidebar with Application_Advanced_NAT_control.js (3 cards: ALG, DMZ Hosts, Virtual Server Configuration) and in User_Sidebar with Application_Advanced_NAT_u_control.js (2 cards: DMZ Hosts, Virtual Server Configuration; identical DMZ/virtual-server code, no ALG form/action/GET? It still calls GetAlgTypes to populate DMZ). Admin_Sidebar also serves subadmin with CF_WEB_SIDEBAR_BLACKLIST_SUBADMIN. Live Application_Advanced_NAT_control.js has minor validation hardening vs fw snapshot: remotehost condition combined but equivalent; IpPrefixLen now rejects <=0 as well as >32 (empty invalid). DMZ visibility: .container-fluid click handler in Global_event_monitor shows/hides #B_ip_Table parent div based on dmzcap hidden value, called immediately. Server_Add_success used as success callback for all 4 forms incl delete and add; it unconditionally calls both Virtual_Server_List_init() and GetAlgTypes refetch. Virtual server table rows inserted with raw response values (no HTML escaping).

## `app_mqtt` — MQTT

Control JS: `Application_MQTT_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/getMqttConfig` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `mqtt_config_save` | Save MQTT Configuration | `POST boaform/getASPdata/formMqttConfig` | no | mqttConnectStatus, mqttEnable, mqttAddr, mqttUserName, mqttPassword |

Notes: Sidebar id app_mqtt appears in both Admin_Sidebar and User_Sidebar using Application_MQTT_control.js (title literal 'MQTT'); link removed by language_support.js page_attr no_mqtt (bit 5) when disabled. Live firmware adds mqttEnable/mqttUserName/mqttPassword fields compared to fw snapshot tree copy (which has comment 'removed by wzx' and only mqttAddr). Page calls Pageinit() in ready and FMask_init() after Auto_Page_generate. No sample response captured.

## `app_other` — Others

Control JS: `Application_Others_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/showDNSTable` — keyvalue_lines
- `GET boaform/getASPdata/get_wan_name_list` — keyvalue_lines
- `GET boaform/getASPdata/get_UPnP_Page_data` — keyvalue_lines
- `GET boaform/getASPdata/USB_Page_data_init` — keyvalue_lines
- `GET boaform/getASPdata/listUsbDevices` — keyvalue_lines
- `GET boaform/getASPdata/get_Ftp_Page_data` — keyvalue_lines
- `GET boaform/getASPdata/get_Samba_Page_data` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `ddns_enable_toggle` | Enable/disable DDNS service (switch click auto-submits formDDNS with action=sw) | `POST boaform/getASPdata/formDDNS` | no | ddnsEnable, action |
| `ddns_delete_selected` | Delete selected DDNS entries | `POST boaform/getASPdata/formDDNS` | YES | action, ddnsEnable |
| `ddns_add` | Add dynamic DNS entry (popup) | `POST boaform/getASPdata/formDDNS` | no | provider, hostname, ifname, orayusername, oraypassword, dynusername, dynpassword, tzoemail, +6 |
| `upnp_save` | Save UPnP Configuration | `POST boaform/getASPdata/formUpnp` | no | daemon, ext_if |
| `ftp_save` | Save FTP Server settings | `POST boaform/getASPdata/formFtp` | no | EnableFtp, FtpName, FtpPasswd |
| `samba_save` | Save Samba settings | `POST boaform/getASPdata/formSamba` | no | EnableSamba, SambaName, SambaPasswd |
| `usb_backup_config` | Backup configuration to USB partition | `POST boaform/getASPdata/formUSBbak` | no | usbdev, cfgFastRestoreEnable, action |
| `usb_quick_recovery_backup` | Enable Quick Recovery and backup config to USB (switch triggers formUSBbak with action=en) | `POST boaform/getASPdata/formUSBbak` | no | usbdev, cfgFastRestoreEnable, action |
| `usb_restore_config_and_reboot` | Restore configuration from USB and reboot | `POST boaform/getASPdata/formUSBbak` | YES | usbdev, cfgFastRestoreEnable, action |
| `usb_backup_overwrite_confirm` | Delete existing backup and backup again (popup when backup exists) | `POST boaform/getASPdata/formUSBbak` | YES | usbdev, forcebackup |
| `usb_unmount` | Unmount USB storage device | `POST boaform/getASPdata/formUSBUmount` | YES | usbdev |
| `usb_storage_download` | Download remote file to USB storage (Home Storage) | `POST boaform/getASPdata/formStorage` | no | saveDir, user, passwd, port, rmtURL |
| `usb_printer_save` | Save USB Printer device name/maker | `POST boaform/getASPdata/formUsbPrinterSetup` | no | usbPrinterNm, usbPrinterMk |

Notes: Sidebar id app_other appears in both Admin_Sidebar and User_Sidebar using Application_Others_control.js (title literal 'Others'); Admin_Sidebar also used for subadmin with CF_WEB_SIDEBAR_BLACKLIST_SUBADMIN. Page assembles cards dynamically in this order: Other_Page (DDNS form+table), UPnP_Page (GET get_wan_name_list evaluated at script load), Ftp_Page, Samba_Page (both rendered before init GETs may remove them), then ready runs DDNS_window_init (also calls DDNS_interface_choose_init -> second GET get_wan_name_list), DDNS_Table_List_init (GET showDNSTable), UPnP_Page_init (GET get_UPnP_Page_data), USB_function_page_init (GET USB_Page_data_init; conditional GET listUsbDevices), Ftp_Page_init (GET get_Ftp_Page_data), Samba_Page_init (GET get_Samba_Page_data), then .container-fluid click handler (disables Samba/FTP name/pass when corresponding enable switch is 0; hides UPnP_Page_row if get_wan_name_list_data contains nolist) invoked immediately. Also earlier .container-fluid click handler inside DDNS_window_init hides/shows #B_ext_if_Table parent based on UPnP input daemon=='0'. USB section: if USB_PORT undefined/'0' no USB UI generated; if USB_state!='LANG_CONNECTED' connected forms not generated, only status + #USB_STATE_REFRESH button (label Refresh, btn-info, click calls USB_function_page_init) and USB Printer card if printer fields present; if USB_state=='LANG_CONNECTED' generates USB_CONFIG_FORM, USB_Unmount_FORM, USB_Store_FORM, USB Printer card. All ajaxForm POSTs get hidden csrfMask injected by FMask_init; popup forms call FMask_init after generation. Auto_Page_generate renders submit buttons outside </form> (form closes before submit) but JS binds click to $(form).submit().

## `diag_net` — Network Diagnostics

Control JS: `Diagnose_Network_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/get_ALL_rt_interface_name` — keyvalue_lines
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `ping_test` | PING Test | `POST boaform/getASPdata/formPing` | no | target_addr, waninf |
| `tracert_test` | Tracert Test | `POST boaform/getASPdata/formTracert` | no | target_addr, waninf |
| `dump_ping_info` | Poll/collect ping output | `POST boaform/getASPdata/dumpPingInfo` | no |  |
| `dump_trace_info` | Poll/collect traceroute output | `POST boaform/getASPdata/dumpTraceInfo` | no |  |
| `tr069_inform` | TR-069 Inform (manual) | `POST boaform/getASPdata/formTr069Diagnose` | no |  |
| `tr069_upload_status_poll` | Poll TR-069 Inform result | `POST boaform/getASPdata/get_tr069_upload_status` | no |  |

Notes: Page card #Diagnose_Net_row title LANG_NETWORK_DIAGNOSTICS ('Network Diagnostics') creates containers #first_place (ping/tracert form), #second_place (form go_ping_form), #third_place (form go_tracert_form), #tr069_place (tr069_place_form). Diagnose_Net_Page sections: 1 containers, 2 Diagnose_Net_form (target_addr + waninf + Ping/Tracert buttons), 3 go_ping_form, 4 go_tracert_form, 5 TR069 Inform card/form, 6 tr069_place_form. Admin_Sidebar and User_Sidebar both include Diagnose_Network_control.js. The _u variant Diagnose_Network_u_control.js in firmware tree omits TR069 sections 5/6 and clears default menu before filling get_ALL_rt_interface_name, but live JS is Diagnose_Network_control.js and includes TR069. All GET helpers are synchronous (OneForAll sets $.ajaxSetup async false then restores true). No live/status samples exist for these endpoints.

## `diag_loop` — Loopback Test

Control JS: `Diagnose_LoopBack_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/initLBDPage` — keyvalue_lines
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `lbd_config_save` | Save Loopback Detection settings | `POST boaform/getASPdata/formLBD` | no | enable, exist_period, cancel_period, ether_type, vlans |

Notes: Page has two cards: #loop_back_config_row title LANG_LOOPBACK_TEST ('Loopback Test') with form, and #loop_back_detect_table title LANG_PORT_LOOPBACK_DETECT_STATE ('Port Loopback Detect State') with appended static table headers LANG_PORT ('Port') / LANG_STATUS ('Status') and tbody #loop_back_status. Admin-only in Admin_Sidebar (id diag_loop); absent from User_Sidebar. Related MIB config keys: LBD_ENABLE, LBD_EXIST_PERIOD, LBD_CANCEL_PERIOD, LBD_ETHER_TYPE, and LBD_VLAN_TBL chain with vid entries.

## `port_mirror` — Port Mirror

Control JS: `Diagnose_PortMirror_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/PortMirrorPortList` — keyvalue_lines
- `GET boaform/getASPdata/initPagePortMirror` — keyvalue_lines
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `port_mirror_set` | Set/apply Port Mirroring | `POST boaform/getASPdata/formPortMirror` | YES | sport, dport, action |
| `port_mirror_clear` | Reset/clear Port Mirroring | `POST boaform/getASPdata/formPortMirror` | YES | sport, dport, action |

Notes: Single card/table #port_mirror_config_row title LANG_PORTMIRROR ('Port Mirror'); form fields Source Port, Destination Port, hidden action, two submit buttons (Submit btn-primary and Reset btn-danger). Both Admin_Sidebar and User_Sidebar include Diagnose_PortMirror_control.js (id port_mirror). Port Mirror itself is explicitly considered destructive in the spec guidelines. No live/status samples captured; PortMirrorPortList and initPagePortMirror formats inferred from JS parser + binary strings.

## `diag_self` — Self-diagnosis

Control JS: `Diagnose_Self_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/get_pon_debug_status` — keyvalue_lines
- `GET boaform/getASPdata/tcpdump_status` — keyvalue_lines
- `GET boaform/getASPdata/get_serial_log_enable` — text
- `GET boaform/getASPdata/serial_log_download` — binary
- `GET boaform/getASPdata/diag_log_download` — binary
- `GET boaform/getASPdata/wlan_capture_status` — keyvalue_lines
- `GET boaform/getASPdata/tcpdump_download` — binary
- `GET boaform/getASPdata/wlan_cap_download` — binary
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `self_diagnose_run` | Start/poll Self-diagnosis | `POST boaform/getASPdata/self_diagnose` | no | method, action, result, diag_type |
| `self_diagnose_repair` | Execute Repair (self-diagnose fix phase) | `POST boaform/getASPdata/self_diagnose` | YES | method, action, result, diag_type |
| `set_pon_debug_status` | Toggle PON Debug status | `POST boaform/getASPdata/set_pon_debug_status` | YES | pon_debug_status |
| `clear_serial_log` | Clear Serial Log | `POST boaform/getASPdata/clear_serial_log` | YES |  |
| `tcpdump_process` | Start/Stop WAN packet capture (tcpdump) | `POST boaform/getASPdata/tcpdump_process` | YES | tcpdump_mode, tcpdump_ifIndex, tcpdump_action |
| `wlan_capture_form` | Start/Stop WLAN frame capture | `POST boaform/getASPdata/wlan_capture_form` | YES | w_capture_type, wlan_capture_action |

Notes: Page id diag_self, title LANG_SELF_DIAGNOSE ('Self-diagnosis'), admin-only in Admin_Sidebar. On $(document).ready(): diag_page_init() builds #diagPageRow card/form selfDiagForm and binds #saveLog_btn (download GET diag_log_download) and #fix_btn (Execute Repair); serial_log_download_page_init() conditionally builds #serial_log_download card with clear_serial_log form and buttons #sure_clear_serial_log/#download_serial_log; oam_omci_log_page() always builds #oam_omci_log_page card/form oam_omci_log_form + switch + submit and calls reflash_data(); if (g_page_attr.no_wifi6) wlan_cap_init() builds #wlan_cap card/form; download_pcap_init() removes/destroys and rebuilds #tcpdump_tools card/form tcpdump_form and calls FMask_init(); conflict_prevent() ensures Self-diagnose Start button and tcpdump Start button are mutually disabled based on visibility (#selfDiagStart_Table vs #tcpdump_start css display), and is also called at end of str_result_process and refresh_page. Note hidden #saveLog_btn/#fix_btn visibility: #saveLog_btn_Table hidden initially, shown when self-diagnose response method=='end'; #fix_space/#fix_btn_Table hidden initially, shown when fix_check response fix_check==1. All GET endpoints in this page are read via getASPdata() (normal /boaform/getASPdata/...) or getData('/boaform/getASPdata/...') which double-prefixes '/boaform//boaform/...' as noted. No live/status samples captured for any diag_self endpoint.

## `diag_ap` — AP Detect

Control JS: `Diagnose_AP_Detect_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/available_wlan_for_ap_detect` — text
- `GET boaform/getASPdata/wlSiteSurveyTbl_2G` — json
- `GET boaform/getASPdata/wlSiteSurveyTbl_5G` — json
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

Notes: Page id diag_ap, sidebar title literal 'AP Detect' (Admin_Sidebar and User_Sidebar both include; lang key LANG_AP_DETECT='AP Detect' exists). Card id AP_Search_list title 'AP Detect' (switch std '2' passed as third element in APG.new row ['AP_Search_list','AP Detect','2']). Contents: btn-group row B... ap_type label LANG_BAND ('Band') with dynamic options from available_wlan_for_ap_detect; button #detect_again label LANG_DETECT ('Detect') with style margin-bottom: 8px; div#ap_search_list.table-striped. After building page JS executes PM.ap_type.val('1') (sets hidden input name ap_type to '1'; via Page_map -> set_obj_data_to_html highlights matching button value 1/2.4G if it exists), binds #detect_again click -> detect(), calls FMask_init(). detect() empties #ap_search_list and re-renders table via APG.new_tbl from JSON endpoint chosen by PM.ap_type.val()=='1' ? wlSiteSurveyTbl_2G : wlSiteSurveyTbl_5G. No POST actions on this page; AP table initially empty until Detect clicked. No live samples captured.

## `diag_iperf` — Iperf Test

Control JS: `Diagnose_Iperf_Test_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/getWlanCliDetailInfo` — amp_keyvalue
- `GET boaform/getASPdata/iperfTestStatus` — text
- `GET boaform/getASPdata/getIperfRecord` — binary
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `iperf_test_start` | Start Iperf Test for selected client | `POST boaform/getASPdata/formIperfTest` | no | mac |

Notes: Page id diag_iperf, admin-only in Admin_Sidebar (sidebar entry uses literal 'Iperf Test' title with id diag_iperf; absent from User_Sidebar). Card #iperf_test_page plus appended #iperf_test_status div, #sta_list table, and Online Device heading. Note live page_attr=56627201 has bit14 clear => no_diag_iperf_test=1 per language_support bit mapping, but Diagnose_Iperf_Test_control.js does not check g_page_attr.no_diag_iperf_test (probably menu/firmware custom may hide/disable elsewhere; sidebar static includes it). No live/status samples for these endpoints except empty getWlanCliDetailInfo files.

## `mgmt_device` — Device Manage (LANG_DEVICE_MANAGEMENT)

Control JS: `Management_Device_control.js` · Access: admin, subadmin, user

**Read endpoints**
- `GET boaform/getASPdata/initPageSysSchedule` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `commit_reboot` | Commit and Reboot | `POST boaform/getASPdata/formNewReboot` | YES |  |
| `scheduled_reboot` | Timely Reboot (scheduled auto reboot) | `POST boaform/getASPdata/formSysSchedule` | YES | day, hour, minute |
| `restore_default_config` | Restore Default | `POST boaform/getASPdata/formNewReboot` | YES | reset |
| `restore_factory_configuration` | Restore factory configuration | `POST boaform/getASPdata/formNewReboot` | YES | reset |
| `download_config` | Download configuration (formMgmConfig -> lastgood.xml) | `POST boaform/getASPdata/formMgmConfig` | no |  |
| `save_current_as_default` | Save current as default | `POST boaform/getASPdata/formMgmCurrToDfConfig` | YES |  |
| `cancel_custom_default` | Cancel self custom default | `POST boaform/getASPdata/formMgmCancleDfConfig` | YES |  |
| `upload_config` | Upload Configuration (.xml) | `POST boaform/getASPdata/formMgmConfigUpload` | YES | binary |
| `upload_config_as_default` | Upload As Default | `POST boaform/getASPdata/formMgmDfConfigUpload` | YES | binary |
| `maintain_finish` | End Maintain (notify TR069/ITMS) | `POST boaform/getASPdata/formFinishMaintenance` | no | action |
| `firmware_upload` | Upgrade Image (firmware .tar upload) | `POST boaform/getASPdata/formUpload` | YES | binary |

Notes: Access: Admin_Sidebar entry ['Management_Device_control.js','LANG_DEVICE_MANAGEMENT','mgmt_device'] used for page_priv 1 (admin, index.html) and 2 (subadmin, index_s.html); User_Sidebar uses Management_Device_u_control.js instead. Sidebar blacklist CF_WEB_SIDEBAR_BLACKLIST_ADMIN/SUBMIN empty on live. Global CSRF: FMask_init GET /boaform/getASPdata/FMask injects hidden csrfMask into every form (all POST actions). Auto_Page_generate submit buttons invoke check callback if present, show #waiting_animation, set async, then form.submit(); ajaxForm (jquery.form) intercepts flagged forms ('1'): default handler treats response == 'success' as success (alert LANG_SUBMIT_SUCCESS + optional callback) and anything else as fail (alert L(data) if it is a lang key). Custom download/firmware callbacks exploit the fail branch to receive raw response body. Page card order: Upgrade Image (conditional) then Commit/Reboot, Timely Reboot, Load Default, Current Configuration Management (Download, Save current as default, Cancel self custom default), Upload Configuration Management, Upload when End Maintain. On live, page_attr=56627201 (live/custom_page.txt) and CF_WEB_UPGRADE=1 etc. No captured sample responses for these endpoints in capture-files/live or capture-files/status-samples; formMgmConfig capture is portal-capture/curl_verbose.txt. | User-sidebar version: User_Sidebar entry ['Management_Device_u_control.js','LANG_DEVICE_MANAGEMENT','mgmt_device'] for page_priv 0 (index_u.html). Only two cards generated: Commit/Reboot and Timely Reboot, plus conditional firmware Upgrade card (CF_WEB_UPGRADE 2/3; live value 1 => hidden). No factory reset, config download/upload, save/cancel default, or maintain finish forms exist in this file. Document ready hides nonexistent #set_current_config_to_default_submit_Table, #cancel_current_config_to_default_submit, #Upload_Config_file_to_default_submit. Same FMask csrfMask injection and ajaxForm response handling as admin page.

## `mgmt_user` — User Manage (LANG_USER_MANAGEMENT)

Control JS: `Management_User_control.js` · Access: admin, subadmin, user

**Read endpoints**
- `GET boaform/getASPdata/initManageUserPage` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `change_password` | Change password | `POST boaform/getASPdata/new_formPasswordSetup` | no | oldUserName, oldPasswd, newPasswd, affirmPasswd |

Notes: Present in BOTH Admin_Sidebar and User_Sidebar under id mgmt_user (page_priv 1 admin, 2 subadmin, 0 user). Document ready uses $(document.ready).ready(...) quirk (still registers callback). Card title LANG_USER_MANAGEMENT 'User Manage'; tips LANG_MGM_USER_PASSWORD_RULE1-4. No explicit ajaxForm flag in table definition; submit click uses check_passwd and jQuery form plugin ajaxForm submits via XHR. No destructive actions.

## `mgmt_log` — Log Manage (LANG_LOG_FILE_MANAGEMENT)

Control JS: `Management_Log_File_control.js` · Access: admin, subadmin

**Read endpoints**
- `GET boaform/getASPdata/get_System_log_Page_data` — keyvalue_lines
- `GET boaform/getASPdata/get_user_log_status` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `save_syslog_config` | System Log configuration | `POST boaform/getASPdata/formSysLogConfig` | no | syslogEnable, recordLevel, dispLevel, sysMode, logAddr, logPort |
| `system_log_list` | Access Records (view system log popup) | `POST boaform/getASPdata/sysLogList` | no | target |
| `system_log_clear` | Clear Records | `POST boaform/getASPdata/formSysLog` | YES | action |
| `system_log_download` | Download Log | `POST boaform/getASPdata/formSysLog` | no | action |
| `user_log_toggle` | User Log Enable | `POST boaform/getASPdata/from_user_log_status` | no | user_log_enable |
| `user_log_show` | Show User Log (popup, GET) | `GET boaform/getASPdata/get_user_log` | no |  |
| `user_log_download` | Download User Log (GET) | `GET boaform/getASPdata/get_user_log` | no |  |

Notes: Access: Admin_Sidebar entry ['Management_Log_File_control.js','LANG_LOG_FILE_MANAGEMENT','mgmt_log'] for admin/subadmin. LIVE GATING SURPRISE: live custom_page.txt page_attr=56627201 (0x3601001) has bit8=0 => g_page_attr.no_sys_log=true => proc_page_custom() removes sidebar link a[js='Management_Log_File_control.js'] (Log Manage hidden in live sidebar), and bit16=0 => g_page_attr.no_web_user_log=true => User_Config_Log_Page_init() skipped and #User_Config_Log_Page removed from DOM. JS file/endpoints remain as documented if loaded directly. Log_Page has 4 rows: System Log Config card, LOG Info card (shows #show_log and #clr_and_savelog), showlog form (popup viewer), clr/saveLog form. LOG_PM = Auto_Page_generate(Log_Page). No sample responses for these endpoints in capture-files/live or status-samples.

## `mgmt_other` — Other Manage (LANG_OTHER_MANAGEMENT)

Control JS: `Management_Other_control.js` · Access: admin, subadmin

**Read endpoints**
- `GET boaform/getASPdata/initWANModePage` — keyvalue_lines
- `GET boaform/getASPdata/initDevTypePage` — keyvalue_lines
- `GET boaform/getASPdata/initRSTBTNpage` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `wan_mode` | Uplink Mode / WAN mode configuration | `POST boaform/getASPdata/formWANMode` | YES | AutoPonMode, PonMode, wanphypt |
| `devtype` | Device Type configuration (SFU/HGU) | `POST boaform/getASPdata/formDevType` | YES | DeviceType |
| `reset_button_mode` | Reset Button configuration (Block Reset Button / RSTMode) | `POST boaform/getASPdata/formRstMode` | no | RSTMode |
| `menu_layout` | Menu Layout Select (menu type) | `POST boaform/getASPdata/set_menu_type` | no | is_vertical_layout |

Notes: Access: Admin_Sidebar entry ['Management_Other_control.js','LANG_OTHER_MANAGEMENT','mgmt_other'] for admin/subadmin. document.ready calls Wan_Mode_Page_Init(), RSTBTN_Page_Init(), DevType_Page_Init(), Page_Select_Menu_Type(), FMask_init() in that order; all three GET init requests fire even when cards are conditionally hidden. LIVE VISIBILITY from live-samples/custom_page.txt: CF_WEB_PONMODE=1 (Uplink Mode shown), CF_WEB_RSTBTN_BLOCK=0 (ReSet Configuration hidden), CF_WEB_CFG_DEVTYPE=0 (Device Type hidden), CF_WEB_LAN_UPLINK_MODE=0 (LAN uplink option + wanphypt row hidden), page_attr=56627201 (bits24,25 -> LAN1/LAN2 port options only), and get_custom_menu_type undefined (Menu Layout hidden). So only Uplink Mode card appears on live. All POST forms get csrfMask injected by FMask_init.

## `net_client` — Wifi Client

Control JS: `Network_ClientMangement_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/getWlanCliDetailInfo` — amp_keyvalue

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `client_config_update` | Configure client rate limits and internet ban (per-client popup) | `POST boaform/getASPdata/wlanCliDetailConfig` | no | uploadLimit, downloadLimit, ban, mac, onTime, offTime |

Notes: Sidebar entry in both Admin_Sidebar and User_Sidebar: ['Network_ClientMangement_control.js','LANG_WLAN_CLIENT_MANGEMENT','net_client'] (LANG_WLAN_CLIENT_MANGEMENT='Wifi Client'); subadmin also uses Admin_Sidebar. Visibility gated by custom_page page_attr bit 7: p=parseInt(g_page_cstmfun.page_attr); g_page_attr.no_wlan_cli_mgm=!(p & 1<<7); when set, language_support.js removes sidebar links for Network_ClientMangement_control.js, Network_FamilyGroupManagement_control.js, Status_Wireless_Performance_control.js, Diagnose_Iperf_Test_control.js. Live live-samples/custom_page.txt has page_attr=56627201 (bit 7 = 0) so g_page_attr.no_wlan_cli_mgm=1 and those sidebar entries are hidden on live firmware, though the control JS is present. Page UI: custom #clientList_row card appended into #container with header L('LANG_WLAN_CLIENT_MANGEMENT') and local search <input name='search' placeholder='Search'> (filters in-memory list case-insensitively by host/mac/ip on each 2 s redraw, no request). Row display: host icon based on host substring DESKTOP/PC/LAPTOP, upload/download rate via rateTranslate (upload_rate/download_rate treated as Kbps; live list sample format unknown because getWlanCliDetailInfo returned empty), link_time via timeTranslate (seconds -> d:hh:mm:ss; live JS has a bug using %8600 instead of %86400), IP, uppercase MAC. Indicators: compress icon when download_limit!=0 or upload_limit!=0, clock icon when onTime!=offTime, ban icon when ban==1. No per-client rename, no allow/whitelist, no delete action: client management only sets uploadLimit/downloadLimit/ban (plus legacy hidden onTime/offTime=0). Clicking a non-online/non-optionable row does nothing (class 'justhover:disable gray_picture'). FMask_init() is also called explicitly in configEvent() after constructing the popup form.

## `net_family_gourp` — Parental Control

Control JS: `Network_FamilyGroupManagement_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/getAllCliInfo` — amp_keyvalue
- `GET boaform/getASPdata/get_fml_info` — json
- `GET boaform/getASPdata/get_fml_url_info` — json
- `GET boaform/getASPdata/get_fml_date_info` — json

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `fml_create_group` | Create Family Group | `POST boaform/getASPdata/form_fml_config_set` | no | fml_group_name_fk, config_json |
| `fml_edit_members` | Edit family group members (multi-select client table) | `POST boaform/getASPdata/form_fml_config_set` | no | config_json |
| `fml_url_add_rules` | Add URL rule to family group (URL blacklist) | `POST boaform/getASPdata/form_fml_config_set` | no | config_json, add_url_rules |
| `fml_url_delete_selected` | Delete selected URL rules from family group | `POST boaform/getASPdata/form_fml_config_set` | YES | config_json |
| `fml_date_add_rules` | Add allowed-time rule for family group | `POST boaform/getASPdata/form_fml_config_set` | no | config_json, date_week, on_time, off_time |
| `fml_date_delete_selected` | Delete selected allowed-time rules from family group | `POST boaform/getASPdata/form_fml_config_set` | YES | config_json |
| `fml_delete_group` | Delete Family Group | `POST boaform/getASPdata/form_del_fml` | YES | del_family_index |

Notes: Sidebar entry in both Admin_Sidebar and User_Sidebar: ['Network_FamilyGroupManagement_control.js','LANG_FAMILY_GROUP_MANAGEMENT','net_family_gourp'] (note sidebar id typo 'net_family_gourp'; LANG_FAMILY_GROUP_MANAGEMENT='Parental Control'). Subadmin uses Admin_Sidebar. Hidden by custom_page page_attr bit 7 (no_wlan_cli_mgm): live page_attr=56627201 clears bit 7 so sidebar link removed on live firmware (see language_support.js no_wlan_cli_mgm list), though control JS is served. Page init builds APG.new layout: card id Family_Group_Management title LANG_FAMILY_GROUP_MANAGEMENT, #family_group_list container, #create_family_group button, #refresh_page_info button, and page-level form del_fml_group. refresh_family_list() closes any open layer dialog ($('.layui-layer-close').click()), clears/rebuilds #family_group_list_table with headers Family Group / Family Group Member / URL Rules / Time Rules / Del Family Group. Row buttons per family from get_fml_info: list_fml_mem<idx> 'List' (btn-info, read-only APG.new_flow dialog id fml_list_page<idx> title '<family_name> Members List' width 500 showing member table from in-memory sta_info host/ip/mac, no request), fml_mem_edit<idx> 'Edit' (member multi-select), fml_rule_edit<idx> 'Edit' (URL rules), fml_time_edit<idx> 'Edit' (time rules), fml_group_del<idx> 'Del'. #refresh_page_info click calls refresh_family_list() then MyAlert('Refresh Success'). Multi-step flows are all popup forms posting to form_fml_config_set with a single hidden config_json field; every form success/fail (including errors) invokes refresh_family_list() which re-fetches all 4 GETs and rebuilds the page. No rename-family action is exposed by JS (family_name is carried in JSON payloads; create uses family_index '0'), and no allow-list mode is exposed (URL rules always use url_limit_type '0'; label says blacklist). Live JS getAllCliInfo parser keys clients by host string (duplicates overwrite) unlike fw tree's index-keyed parser.

## `net_catv` — CATV

Control JS: `Network_CATV_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/catvGetStatus` — keyvalue_lines
- `GET boaform/getASPdata/catvConfInfo` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `catv_set_config` | CATV Config (enable/disable CATV) | `POST boaform/getASPdata/formCatv` | no | catv_enable |
| `catv_agc_config` | CATV Basic Settings (AGC thresholds) | `POST boaform/getASPdata/formCatvAGC` | no | agc_range, inoptpwrlow, inoptpwrhigh, rflow, rfhigh, templow, temphigh |

Notes: Sidebar entry only in Admin_Sidebar: ['Network_CATV_control.js',0,'CATV','net_catv'] (title hardcoded 'CATV', no lang key; subadmin also uses Admin_Sidebar; absent from User_Sidebar so access=['admin'] with subadmin inherited). Page is hidden by custom_page page_attr bit 4: g_page_attr.no_catv = !(page_attr & 1<<4); language_support.js page_custom removes sidebar links for Status_CATV_control.js and Network_CATV_control.js when set. Live live-samples/custom_page.txt has page_attr=56627201 whose bit 4 is 0, so no_catv=1 and CATV sidebar entries are hidden on live firmware; control JS still exists. Document ready runs catv_config_page_init() always, then conditionally catv_agcconf_page_init() if g_page_cstmfun.CF_WEB_CATVAGC == '1' (live 0). Unused global var catv_agcconf_page=0 declared. Both cards are separate APG.new page arrays; switches use 0/1 std ('2'); both forms ajaxForm urlencoded with success token 'success' (not redirect). Status page CATV Status is separate Status_CATV_control.js (not in this group).

## `net_qos` — QoS

Control JS: `Network_QoS_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/initQueuePolicy` — keyvalue_lines
- `GET boaform/getASPdata/initQosRulePage` — keyvalue_lines
- `GET boaform/getASPdata/initTraffictlPage` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `qos_policy_config` | QoS Config (IP QoS enable, policy, queue weights) | `POST boaform/getASPdata/formQosPolicy` | no | qosen, QoS_Policy, w0, w1, w2, w3, qen0, qen1, +2 |
| `qos_rule_add_edit` | Add/Edit QoS Classification Rule (formQosRuleEdit) | `POST boaform/getASPdata/formQosRuleEdit` | no | IpProtocolType, name, prio, mdscp, m1p, classtype, conntype, phypt, +20 |
| `qos_rule_delete` | Delete QoS Classification Rule | `POST boaform/getASPdata/formQosRule` | YES | list |
| `qos_rule_apply_enable` | Apply/Enable QoS Classification Rule list (programmatic) | `POST boaform/getASPdata/formQosRule` | no | list |
| `qos_total_bandwidth_apply` | Apply Total Bandwidth Limit (applybandwidth) | `POST boaform/getASPdata/formQosTraffictl` | no | totalBandWidthEn, totalBandwidth, lst |
| `qos_total_bandwidth_cancel` | Cancel Total Bandwidth Limit (cancelbandwidth) | `POST boaform/getASPdata/formQosTraffictl` | no | lst |
| `qos_traffic_rule_add` | Add Traffic Control Rule (formQosTraffictlEdit) | `POST boaform/getASPdata/formQosTraffictlEdit` | no | IPversion, inf, direction, protocol0, srcip, srcnetmask, dstip, dstnetmask, +8 |
| `qos_traffic_rules_delete` | Delete selected Traffic Control Rules | `POST boaform/getASPdata/formQosTraffictl` | YES | lst |

Notes: Sidebar: Admin_Sidebar -> LANG_NETWORK -> Others -> Network_QoS_control.js (id net_qos); not in User_Sidebar, so admin only. Page builds 3 cards at load: QoS Config (id QoS_Config_Row), QoS Classification (id QoS_Classification, table QoS_Rule_List), Traffic Control (id Traffic_ctl_row). Dialog buttons #rule_Add (Add), #Traffic_rule_Add (Add), #Traffic_rule_del (Delete Selected), #Total_BW_Limit_Switch (switch) are bound directly with jQuery, not via submit rows. Note QoS_Config_Page_init is called before QoS_Classify_Page_init and QoS_Traffic_Control_Page_init; Queue_Page_init runs inside QoS_Config_Page_init before QoS_Classification markup exists (fine). Auto_Page_generate switch std '2' means all switches in this page use 0/1. JS visibility helpers body(0)/body(1) hide tables without disabling inputs except where explicitly prop('disabled',true). No captured sample responses exist in capture-files/live or capture-files/status-samples for these endpoints.

## `net_route` — Route

Control JS: `Network_Route_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/showRipIf` — keyvalue_lines
- `GET boaform/getASPdata/get_wan_name_list` — keyvalue_lines
- `GET boaform/getASPdata/showStaticRoute` — keyvalue_lines
- `GET boaform/getASPdata/routeList` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `rip_enable_set` | Enable/Disable RIP (ripSet) | `POST boaform/getASPdata/formRip` | no | rip_on, rip_if, receive_mode, send_mode, ripSet |
| `rip_add` | Add RIP interface entry (ripAdd) | `POST boaform/getASPdata/formRip` | no | rip_on, rip_if, receive_mode, send_mode, ripAdd |
| `rip_delete_selected` | Delete selected RIP entries (ripDel) | `POST boaform/getASPdata/formRip` | YES | rip_on, rip_if, receive_mode, send_mode, ripDel |
| `rip_delete_all` | Delete all RIP entries (ripDelAll) | `POST boaform/getASPdata/formRip` | YES | rip_on, rip_if, receive_mode, send_mode, ripDelAll |
| `static_route_add` | Add Static Route (addRoute) | `POST boaform/getASPdata/formRoute` | no | enable, destNet, subMask, nextHop, metric, interface, select, addRoute, +2 |
| `static_route_update` | Update Static Route (updateRoute) | `POST boaform/getASPdata/formRoute` | no | enable, destNet, subMask, nextHop, metric, interface, select, addRoute, +2 |
| `static_route_delete` | Delete Static Route (delRoute) | `POST boaform/getASPdata/formRoute` | YES | enable, destNet, subMask, nextHop, metric, interface, select, addRoute, +2 |

Notes: Sidebar: Admin_Sidebar -> LANG_NETWORK -> Others -> Network_Route_control.js (id net_route); not in User_Sidebar (admin only). Page has two card sections built by Network_Route_Page_List_init: (1) Network_Route_row LANG_RIP with form Network_Route_form, RIP interface add controls, table #Rip_Config_List with th Interface/Receive Mode/Send Mode and buttons #ripDel / #ripDelAll; (2) Network_Static_Route_row LANG_STATIC_ROUTER with table #Static_Route_List columns Status/Destination/Subnet Mask/Gateway/Metric/Interface and buttons #Static_Route_Add and #Route_Table_show (Show Routes). Note #Route_Table_show triggers GET routeList and opens read-only dialog. Card heading data[2]='2' gives switch std 0/1. No live samples captured for these endpoints.

## `net_time` — Time

Control JS: `Network_Time_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/Network_Time_Page_init` — keyvalue_lines
- `GET boaform/getASPdata/timeZoneList` — keyvalue_lines
- `GET boaform/getASPdata/get_wan_name_list` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `time_config_save` | Time / SNTP configuration (formTimezone) | `POST boaform/getASPdata/formTimezone` | no | ntpEnabled, tmzone, dstEnabled, ntpServerHost1, ntpServerOther1, ntpServerHost2, ntpServerOther2, if_type, +2 |

Notes: Sidebar: Admin_Sidebar -> LANG_NETWORK -> Others -> Network_Time_control.js (id net_time) AND User_Sidebar -> LANG_NETWORK -> Others -> Network_Time_control.js (id net_time), so access admin+user (also visible to subadmin via Admin_Sidebar blacklist logic). Page title LANG_TIME. Card id Time_Page_row, heading LANG_TIMER_CONFIG. Rows: tips #Time_tips, form Time_form with switch/menus/text/submit. syn_type_map and Global_click_monitoring UI quirks noted above. No live sample responses captured for these endpoints.

## `net_tr069` — TR069

Control JS: `Network_TR069_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/Network_TR069_Page_init` — keyvalue_lines
- `GET boaform/getASPdata/cwmpBlockList` — keyvalue_lines
- `GET boaform/getASPdata/cwmpBlockMode` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `tr069_client_config` | TR069 Client Configuration (formTR069Config) | `POST boaform/getASPdata/formTR069Config` | no | acsCwmpFlag, acsURL, acsUser, acsPwd, certauth, inform, informInterval, connReqUser, +2 |
| `tr069_loid_config` | LOID Config (formUserReg) | `POST boaform/getASPdata/formUserReg` | no | loid, password |
| `tr069_gpon_sn_password` | PonPwd Config (formUserReg2) | `POST boaform/getASPdata/formUserReg2` | no | gponsn, snpassword |
| `tr069_ca_cert_upload` | Upload Trusted CA Certificate (formTR069CACert) | `POST boaform/getASPdata/formTR069CACert` | YES | binary |
| `tr069_ca_cert_delete` | Delete uploaded TR069 CA Certificate (formTR069CACertDel) | `POST boaform/getASPdata/formTR069CACertDel` | YES |  |
| `tr069_stun_config` | STUN Config (formTR069ConfigStun) | `POST boaform/getASPdata/formTR069ConfigStun` | no | stun_enable, stunsvraddr, stunsvrport, stunsvruname, stunsvrupasswd |
| `tr069_acl_add` | Add TR069 WAN ACL entry (formCwmpBlock action=add) | `POST boaform/getASPdata/formCwmpBlock` | no | cwmpaclIpaddr, cwmpaclMaskbit, action |
| `tr069_acl_delete` | Delete selected TR069 WAN ACL entries (formCwmpBlock action=delete) | `POST boaform/getASPdata/formCwmpBlock` | YES | action |

Notes: Sidebar: Admin_Sidebar -> LANG_NETWORK -> Others -> Network_TR069_control.js (id net_tr069) AND User_Sidebar -> LANG_NETWORK -> Others -> Network_TR069_control.js (id net_tr069), so access admin+user. Page title LANG_TR069. TR069_Client_Page has length 6 sections rendered via Auto_Page_generate(TR069_Client_Page, '200px'): 1 #TR069_Client_row, 2 #LOID_Config_row, 3 #PWD_Config_row, 4 #CA_Upload_row (raw HTML), 5 #STUN_Config_row, 6 Cwmp_Acl_row (#Cwmp_Acl_row) appended conditionally. All card rows have data[2]='2' so switches use 0/1. Global_click_monitoring toggles visibility of TR069/STUN fields and binds #Cwmp_Acl_Del; triggered on load. Document ready order: Auto_Page_generate -> Network_TR069_Page_init -> check_CA_file_exist -> set_obj_data_to_html -> CA_File_Page_init -> Cwmp_Acl_Add_Config_window_init -> Cwmp_Acl_List_init -> cwmpBlockMode check -> Global_click_monitoring -> ajaxForm handlers for CA_Upload_form/CA_File_Del_form. No live samples captured for TR069 endpoints (only get_tr096_status sample exists, used by Status_WAN not this page).

## `net_wan` — WAN

Control JS: `Network_WAN_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/initPageEth` — keyvalue_lines
- `GET boaform/getASPdata/get_Reserve_Vlan` — text
- `GET boaform/getASPdata/get_system_mtu` — keyvalue_lines
- `GET boaform/getASPdata/get_wan_bind_list` — json
- `GET boaform/getASPdata/new_ShowPortMapping` — keyvalue_lines
- `GET boaform/getASPdata/sys_portmap` — json
- `GET boaform/getASPdata/init_NAT_Setting` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `wan_save_link` | Save WAN connection (button WAN_Config_Submit) | `POST boaform/getASPdata/formEthernet` | no | lkname, lkmode, IpProtocolType, ipmode, napt, vlan, vid, vprio, +33 |
| `wan_delete_link` | Delete selected WAN connection (button WAN_Config_Del, destructive) | `POST boaform/getASPdata/formEthernet` | YES | lkname, lkmode, IpProtocolType, ipmode, napt, vlan, vid, vprio, +33 |
| `wan_save_nat` | Save NAT type (button NAT_Config_Submit) | `POST boaform/getASPdata/formNat` | no | nat_type |

Notes: Page id net_wan (Admin_Sidebar + User_Sidebar, title LANG_WAN="WAN"). Two cards: 'WAN Config' (#Network_WAN_Row, form Network_WAN_form) and 'NAT Config' (#NAT_Choose_row, form NAT_Choose_form). Page-level flow: document.ready runs Reserve_vlan_process(get_Reserve_Vlan), get_system_mtu(), then WAN_MAIN() which builds forms, calls Binding_selection_operate_init/hide_init, WAN_PAGE_LOGIC, NAT_Data_init, clicks .B_lkname first option ("new") to load default_data, and calls FMask_init. On load new default_data is applied then JS overrides lkmode=0, ipmode=0, AddrMode=1, dnsMode=1, IpProtocolType=3, disableLanDhcp=1, iapd=1 and clears binding selection. Existing WAN selection fills fields from WAN_DATA[option text]; sets lkmode from cmode>=1?1:0; derives ipmode: cmode==2 -> 2 (PPPoE), else if IpProtocolType=="2" && cmode=="1" && AddrMode in {16,1,32} -> 0, else if IpProtocolType=="2" && cmode=="1" -> 1, else if cmode!=0 && ipDhcp==0 && cmode==1 -> 1, else 0; restores itfGroup bit selections; fills pppUsername from htmlDecode(decode64(encodePppUserName)). Event handlers: #Network_WAN_Row click recomputes field visibility/values (napt, itfGroup, vid/vprio, PPP fields, static IP fields, DNS fields, IPv6/DS-Lite fields, AddrMode options, WAN_Config_Del visibility); .B_lkmode and .B_AddrMode clicks adjust related fields; ipmode buttons set mtu/dns defaults. Live custom_page values affect UI: CF_WAN_CUSTOM_SERVICE=IPTV (renames option 2052), CF_WAN_PPPOE_HIDE_SERNAME=0 (show service-name), CF_WAN_PPPOE_SERNAME=- (not readonly), page_attr=56627201 -> no_voip=1 removes applicationtype options 4-7 via global page_custom. Generic ajaxForm_init error behavior: data!='success' -> hide waiting, call fail cb, alert L(data) only if L(data)!=data. All POST forms need csrfMask.

## `net_lan` — LAN

Control JS: `Network_LAN_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/init_dhcpmain_page` — keyvalue_lines
- `GET boaform/getASPdata/showMACBaseTable` — keyvalue_lines
- `GET boaform/getASPdata/IPv6_LAN_Page_init` — keyvalue_lines
- `GET boaform/getASPdata/IPv6_RA_Config_init` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `lan_save_ipv4` | Save IPv4 LAN / DHCP server settings (button lan_v4_submit) | `POST boaform/getASPdata/formDhcpd` | no | uIp, uMask, uDhcpType, dhcpRangeStart, dhcpRangeEnd, ulTime, ipv4landnsmode, Ipv4Dns1, +3 |
| `lan_save_ipv6` | Save IPv6 LAN / DHCPv6 settings (button lan_v6_submit) | `POST boaform/getASPdata/formDhcpServerV6` | no | lanIpv6addr, ipv6landnsmode, ext_if_dns, Ipv6Dns1, Ipv6Dns2, ipv6lanprefixmode, ext_if_prefix, lanIpv6prefix, +5 |
| `lan_add_dhcp_reserve` | Add DHCP MAC/IP reservation (dialog form lan_dhcp_reserve_add, submit f_reserve_dhcp_submit) | `POST boaform/getASPdata/formMacAddrBase` | no | macAddr_Dhcp_a, ipAddr_Dhcp_a, action |
| `lan_delete_dhcp_reserve` | Delete selected DHCP reservation (button dhcp_reserve_rm, destructive) | `POST boaform/getASPdata/formMacAddrBase` | YES | macAddr_Dhcp_d, ipAddr_Dhcp_d |
| `lan_save_ra` | Save IPv6 RA / radvd configuration (button ra_config_submit) | `GET boaform/getASPdata/formRadvdSetup` | no | radvd_enable, AdvManagedFlagAct, AdvOtherConfigFlagAct, MaxRtrAdvIntervalAct, MinRtrAdvIntervalAct |

Notes: Page id net_lan (Admin_Sidebar + User_Sidebar, title LANG_LAN="LAN"). document.ready calls lan_ipv4_page(), reserve_mac_ip_page(), lan_ipv6_page(), ra_config_page(), FMask_init(). Uses APG helper (Auto_Page_generate.js) with four cards/forms on one page. All forms get csrfMask via FMask_init; APG forms use standard ajaxForm_init success/fail semantics (data=="success" -> success cb + MyAlert(LANG_SUBMIT_SUCCESS); else fail cb + MyAlert(L(data)) if translatable). DHCP reservation table clicking rows toggles td_select and fills hidden macAddr_Dhcp_d/ipAddr_Dhcp_d; Add button opens layer flow. Legacy unused variables/functions: check_IP_Range() references undefined lan_IP_ST and is not called; var tar=#LAN_row_3 unused; #reserve_lan_dhcp_submit hide targets missing element.

## `net_mtu` — MTU

Control JS: `Network_MTU_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/get_system_mtu` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `mtu_set` | Set System Max MTU (button MTU_Submit) | `POST boaform/getASPdata/formMTU` | no | uMTU |

Notes: Page id net_mtu (Admin_Sidebar only, NOT in User_Sidebar; sidebar label LANG_MTU="MTU"). Single card/row Net_MTU_row with form MTU_form. Network_MTU_control.js document.ready calls Net_MTU_init(), Auto_Page_generate(Net_MTU), then fetches get_system_mtu, set_obj_data_to_html, and global FMask_init timer injects csrfMask. set_mtu_success callback defined before NET_MTU_data variable declaration (var hoisting fine). No explicit FMask_init call in this control file; global language_support.js setTimeout(FMask_init,1000) and ajaxForm_init handle csrfMask.

## `net_bind` — Binding

Control JS: `Network_Binding_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/initPagePBind` — keyvalue_lines
- `GET boaform/getASPdata/new_ShowPortMapping` — keyvalue_lines
- `GET boaform/getASPdata/get_Reserve_Vlan` — text

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `binding_set_vlan_mapping` | Save per-port bind mode / VLAN mapping (dialog submit button binding_vlan) | `POST boaform/getASPdata/formVlanMapping` | no | Frm_Mode, if_index, Frm_VLAN0a, Frm_VLAN0b, Frm_VLAN1a, Frm_VLAN1b, Frm_VLAN2a, Frm_VLAN2b, +2 |

Notes: Page id net_bind (Admin_Sidebar only, NOT in User_Sidebar; sidebar label LANG_BIND="Binding"). Control manually appends #container HTML card title L("LANG_BIND_CONFIG")="Bind Settings" with table #binding_table columns Port (LANG_PORT), Bind Mode (LANG_BIND_MODE), VLAN Binding (VLAN + LANG_BIND), Edit (LANG_EDIT). Init calls initPagePBind then Binding_table_init (new_ShowPortMapping) then Page_data_init then flow_window_init; $(document.ready).ready wrapper still runs on DOM ready because jQuery.fn.ready ignores collection. Each row has wrench icon to open VLAN/bind dialog; no add/delete rows on this page. Global page_custom removes #binding_table rows and #Binding_selection port divs for no_lan1..5 flags based on custom_page page_attr bits (live page_attr=56627201: bits 24,25 set so only LAN1,LAN2 kept; LAN3-5 removed).

## `net_dual` — Band Steering

Control JS: `Network_BandSteering_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/initBandSteeringPage` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `band_steering_save` | Save Band Steering settings (button quick_guide_config_final_submit) | `POST boaform/getASPdata/formBandSteering` | no | BandSteeringEn, wifi_name, wifi_password, thresholdHighRssi, thresholdLowRssi |

Notes: Page id net_dual (Admin_Sidebar + User_Sidebar, title "Band Steering"; sidebar lang key is 0 so literal text "Band Steering"). Control builds one page PW_Change_Page_init via Auto_Page_generate with row tips and form band_steering_form. Page init: document.ready calls PW_Change_Page_init(), OneForAll initBandSteeringPage, set_obj_data_to_html, FMask_init(), Global_Click_Monitoring(), triggers #Band_Steering_row.click() to apply disabled state, then binds custom ajaxForm handler. Note literal tip text contains typo "You can modefied band steering to enable and wifi ssid/psk." (not from lang). Live custom_page hides menu entry due CF_WEB_BANDSTEERING_EN=0; page may only be reachable by direct script/hash invocation unless that flag enabled. Global page_custom also no_bandsteering removes sidebar link only.

## `net_2g` — 2.4G

Control JS: `Network_2.4G_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/wlanPageInit_2G` — keyvalue_lines
- `GET boaform/getASPdata/band_init_24G` — keyvalue_lines
- `GET boaform/getASPdata/initWlWpa_data_2G` — keyvalue_lines
- `GET boaform/getASPdata/initSecurityMethod_24G` — keyvalue_lines
- `GET boaform/getASPdata/Multi_AP_Page_init_2G` — keyvalue_lines
- `GET boaform/getASPdata/Wlan_Adv_Data_init_2G` — keyvalue_lines
- `GET boaform/getASPdata/WPS_Page_init_2G` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `basic_wlan_setup_24g` | 2.4G WLAN Basic Setting | `POST boaform/getASPdata/formWlanSetup` | no | wlanDisabled, band, mode, ssid, wlHide, wl_access, wl_wmm_func, chanwid, +9 |
| `security_wlan_24g` | 2.4G WLAN Security | `POST boaform/getASPdata/formWlEncrypt` | no | wpaSSID, security_method, use1x, auth_type, length0, format0, key0, wpaAuth, +12 |
| `multiple_bssid_24g` | 2.4G WLAN Multiple BSSID Settings (Multi-AP) | `POST boaform/getASPdata/formWlanMultipleAP` | no | wl_disable1, wl_band1, wl_ssid1, TxRate1, wl_hide_ssid1, wl_access1, wl_disable2, wl_band2, +11 |
| `advanced_wlan_24g` | 2.4G Advanced | `POST boaform/getASPdata/formAdvanceSetup` | no | fragThreshold, rtsThreshold, beaconInterval, txRate, preamble, protection, aggregation, shortGI0, +4 |
| `wps_disable_2_4g` | WPS Settings - Disable WPS toggle | `POST boaform/getASPdata/formWsc` | no | disableWPS, wlan_idx |
| `wps_pbc_2_4g` | WPS Settings - Start PBC | `POST boaform/getASPdata/formWsc` | no | localPin, triggerPBC, wlan_idx |
| `wps_pin_2_4g` | WPS Settings - Start PIN | `POST boaform/getASPdata/formWsc` | no | peerPin, setPIN, wlan_idx |

Notes: Sidebar: under Network -> LANG_NETWORK -> h6 LANG_WLAN -> entry [Network_2.4G_control.js, 0, '2.4G', 'net_2g'] in both Admin_Sidebar and User_Sidebar. Page builds 5 card sections in one document.ready: BS_PAGE_INIT, SEC_PAGE_INIT, MULTI_AP_PAGE_INIT, ADV_PAGE_INIT, WPS_PAGE_INIT, then Cipher_suite_Click_init(), Global_Click_Monitoring(), clicks first .B_wpaSSID, #2G_WLAN_BASIC_CONFIG_ROW, #MULTI_AP_PAGE_ROW, #ADV_CONFIG_PAGE_ROW, #WPS_PAGE_ROW. Note FMask_init is not called in document.ready here; relies on global setTimeout(FMask_init,1000) and later callbacks. All menu rows are custom dropdowns backed by hidden inputs; switches are custom .switch-3d checkboxes backed by hidden inputs with std ['0','1'] (Page_switch_std=2). SSID list for security is built from GET initWlWpa_data_2G lines, options [entry.index, SSIDName]. Band steering link: sidebar also has entry ['Network_BandSteering_control.js', 0, 'Band Steering', 'net_dual'] (admin+user), gated/removed by page_custom() in language_support.js when g_page_attr.no_bandsteering (derived from g_page_cstmfun.CF_WEB_BANDSTEERING_EN & 1; custom_page.txt shows CF_WEB_BANDSTEERING_EN=0). Network_BandSteering_control.js: GET boaform/getASPdata/initBandSteeringPage (keyvalue_lines) and POST boaform/getASPdata/formBandSteering (fields BandSteeringEn, wifi_name, wifi_password, thresholdHighRssi, thresholdLowRssi, csrfMask; wifi fields disabled when BandSteeringEn==0). No sample response files exist for the 2.4G init endpoints in capture-files/live or capture-files/status-samples (only status-page files like wlStatus_parm.txt, wirelessClientList.txt). Export snapshot portal-capture/export_raw.out shows related config chains WLAN_MBSSIB_TBL (per-index fields encrypt, wpaAuth, wpaPSK, wpaPSKFormat, wlanDisabled, ssid, hidessid, etc.), useful for response names but not proof of exact endpoint payloads.

## `net_5g` — 5G

Control JS: `Network_5G_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/wlanPageInit_5G` — keyvalue_lines
- `GET boaform/getASPdata/band_init_5G` — keyvalue_lines
- `GET boaform/getASPdata/initWlWpa_data_5G` — keyvalue_lines
- `GET boaform/getASPdata/initSecurityMethod_5G` — keyvalue_lines
- `GET boaform/getASPdata/Multi_AP_Page_init_5G` — keyvalue_lines
- `GET boaform/getASPdata/Wlan_Adv_Data_init_5G` — keyvalue_lines
- `GET boaform/getASPdata/WPS_Page_init_5G` — keyvalue_lines
- `GET boaform/getASPdata/get_ALL_wan_interface_name` — keyvalue_lines
- `GET boaform/getASPdata/get_ESM_Page_data` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `basic_wlan_setup_5g` | 5G WLAN Basic Setting | `POST boaform/getASPdata/formWlanSetup` | no | wlanDisabled, band, mode, ssid, wlHide, wl_access, wl_wmm_func, chanwid, +8 |
| `security_wlan_5g` | 5G WLAN Security | `POST boaform/getASPdata/formWlEncrypt` | no | wpaSSID, security_method, use1x, auth_type, length0, format0, key0, wpaAuth, +12 |
| `multiple_bssid_5g` | 5G WLAN Multiple BSSID Settings (Multi-AP) | `POST boaform/getASPdata/formWlanMultipleAP` | no | wl_disable1, wl_band1, wl_ssid1, TxRate1, wl_hide_ssid1, wl_access1, wl_disable2, wl_band2, +11 |
| `advanced_wlan_5g` | 5G Advanced | `POST boaform/getASPdata/formAdvanceSetup` | no | fragThreshold, rtsThreshold, beaconInterval, txRate, preamble, protection, aggregation, shortGI0, +4 |
| `wps_disable_5g` | WPS Settings - Disable WPS toggle | `POST boaform/getASPdata/formWsc` | no | disableWPS, wlan_idx |
| `wps_pbc_5g` | WPS Settings - Start PBC | `POST boaform/getASPdata/formWsc` | no | localPin, triggerPBC, wlan_idx |
| `wps_pin_5g` | WPS Settings - Start PIN | `POST boaform/getASPdata/formWsc` | no | peerPin, setPIN, wlan_idx |
| `easymesh_config_5g` | Easy Mesh Config | `POST boaform/getASPdata/formMultiAP` | no | device_name_text, role, mesh_role, waninf, needEnable11kv, accept_vert_ssid_control |

Notes: Sidebar: [Network_5G_control.js, 0, '5G', 'net_5g'] in both Admin_Sidebar and User_Sidebar, under Network -> LANG_WLAN. Page builds basic/security/multi-AP/advanced/WPS/EasyMesh sections; document.ready calls BS_PAGE_INIT, SEC_PAGE_INIT, MULTI_AP_PAGE_INIT, ADV_PAGE_INIT, WPS_PAGE_INIT, Easy_Mesh_INIT, Cipher_suite_Click_init, Global_Click_Monitoring, clicks first .B_wpaSSID and row headers incl #EM_Config_row. FMask_init relies on global setTimeout 1000ms and callbacks. All switches submit '0'/'1' hidden inputs. Menu rows are custom dropdowns backed by hidden input names. Band steering link: sidebar also exposes Network_BandSteering_control.js id net_dual (admin+user); language_support page_custom removes Band Steering nav entry when g_page_attr.no_bandsteering (CF_WEB_BANDSTEERING_EN bit 0 == 0; custom_page.txt live has CF_WEB_BANDSTEERING_EN=0). Band steering page itself uses GET boaform/getASPdata/initBandSteeringPage and POST boaform/getASPdata/formBandSteering fields BandSteeringEn, wifi_name, wifi_password, thresholdHighRssi, thresholdLowRssi (+csrfMask). Page quirks: 5G channel menu options are filtered against regdomain-specific channel_list_5g*_dfs arrays (index = regdomain_demo value, 17 entries); chanwid/regdomain clicks set chan='20' even though option 20 is commented out; page_custom in language_support.js removes option value '4' from #B_chanwid_Table if !g_page_attr.no_wlan160M; 5G security handles WPA3 methods 16/20 via wpa3ciphersuite_a hidden field but validation tests wpa2ciphersuite_a; Easy Mesh form posts to formMultiAP not formWlanMultipleAP and its GET samples are empty. No captured sample responses for 5G init GETs exist in capture-files/live or capture-files/status-samples.

## `sec_fw` — Firewall

Control JS: `Security_Firewall_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/initPageFirewall` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `firewall_save` | Save Firewall Level and Attack Protection (Security Classify Configuration) | `POST boaform/getASPdata/formFirewall` | no | FirewallLevel, DosEnable |

Notes: Security_Firewall_control.js is tiny and only exposes two settings: firewall level (Low=0, High=2; medium value 1 not exposed in live UI) and DoS/attack protection switch. Card heading LANG_SECURITY_CLASSIFY = 'Security Classify Configuration'. No add/delete lists, no destructive actions. Note the JS variable name typo FIREWLALL_CONFIG_DATA.

## `sec_mac` — MAC Filtering

Control JS: `Security_MAC_Filter_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/rteMacFilterStatus` — keyvalue_lines
- `GET boaform/getASPdata/rteMacFilterList` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `mac_filter_config_save` | Save MAC Filtering Enable and Mode | `POST boaform/getASPdata/formRteMacFilter` | no | EnableMac, macFilterMode |
| `mac_filter_rule_add` | Add MAC Filter Rule (MAC Add dialog) | `POST boaform/getASPdata/formRteMacFilter` | no | action, Mac_Addr, mac_type |
| `mac_filter_rule_delete` | Delete Selected MAC Filter Rule | `POST boaform/getASPdata/formRteMacFilter` | YES | mac_type, Mac_Addr, action |

Notes: Single endpoint boaform/getASPdata/formRteMacFilter serves three forms: config (EnableMac + macFilterMode), delete (mac_type + Mac_Addr + action=rm), and add dialog (action=ad + Mac_Addr + mac_type). Card headings: 'MAC Filtering' (config, tips LANG_WHITE_LIST_COMMENT='MAC address filtering in bridge mode is not supported. Please add a MAC before applying the whitelist.') and 'Filter Rule List' (tips 'The maximum number of entries are 16.' and LANG_MAC_FILTER_ADD_TIPS='After the list is modified, it's needed to submit mac address filter again to take effect.'). Table has a single column 'MAC Address' and only shows rows matching mac_type. Mode buttons in rule list and mode dropdown in config card are cross-synced locally via synbtn()/click handler; changing config mode triggers a list re-GET without saving the config form. Live JS lacks the set_obj_data_to_html(MAC_TBL_DATA) call present in the reference fw snapshot. Accessible to both admin and user roles (User_Sidebar includes sec_mac).

## `sec_url` — URL Filtering

Control JS: `Security_WAN_Access_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/initPageURL` — keyvalue_lines
- `GET boaform/getASPdata/initURLTable` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `url_filter_config_save` | Save URL Filtering Enable and Mode | `POST boaform/getASPdata/formURL` | no | EnableUrl, urlFilterMode |
| `url_filter_rule_add` | Add URL Filter Rule (URL Add dialog) | `POST boaform/getASPdata/AddURL` | no | action, Url_Addr |
| `url_filter_rule_delete` | Delete Selected URL Filter Rule(s) | `POST boaform/getASPdata/AddURL` | YES | Url_Addr, action |

Notes: Sidebar id is sec_url with label LANG_URL_FILTER='URL Filtering'; control filename Security_WAN_Access_control.js is misleading - it implements the LAN URL filter (not WAN access/ACL). Accessible to admin and user roles. No edit action; to change rules delete and re-add. Two forms use /boaform/getASPdata/AddURL (capital A-U-R-L): delete uses action=rm + pipe-delimited Url_Addr, add dialog uses action=ad + single Url_Addr. Live JS includes WhiteList option for urlFilterMode; reference fw snapshot had it commented out.

## `sec_port` — IP/Port Filtering

Control JS: `Security_Port_Filter_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/ipPortFilterConfig` — keyvalue_lines
- `GET boaform/getASPdata/ipPortFilterWhitelist` — keyvalue_lines
- `GET boaform/getASPdata/ipPortFilterBlacklist` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `ip_port_filter_config_save` | Save IP/Port Filtering Enable and Mode | `POST boaform/getASPdata/formPortFilter` | no | ipfilterEnable, ipFilterMode |
| `ip_port_filter_rule_add_whitelist` | Add IP/Port Filter Rule (Add IP/Port Filter dialog) [whitelist mode] | `POST boaform/getASPdata/formPortFilterWhite` | no | filterName, IpProtocolType, protoType, protoTypeV6, sipStart, sipEnd, smask, dipStart, +13 |
| `ip_port_filter_rule_add_blacklist` | Add IP/Port Filter Rule (Add IP/Port Filter dialog) [blacklist mode] | `POST boaform/getASPdata/formPortFilterBlack` | no | filterName, IpProtocolType, protoType, protoTypeV6, sipStart, sipEnd, smask, dipStart, +13 |
| `ip_port_filter_rule_delete_whitelist` | Delete Selected IP/Port Filter Rule(s) [whitelist mode] | `POST boaform/getASPdata/formPortFilterWhite` | YES | action |
| `ip_port_filter_rule_delete_blacklist` | Delete Selected IP/Port Filter Rule(s) [blacklist mode] | `POST boaform/getASPdata/formPortFilterBlack` | YES | action |

Notes: Two cards: #ipPort_filter_row (config form, title 'IP/Port Filtering', switch label 'IP Address Filtering', menu 'Filtering Mode', submit #ipPort_filter_submit) and #filter_list_show (rule list card; header and tips dynamically switched between 'BlackList Config'/'WhiteList Config' and LANG_BLACK_LIST_NOTE/LANG_WHITE_LIST_NOTE). Table columns: Name, Protocol, Source IP Address, Source Subnet Mask, Source Port, Destination IP Address, Destination Subnet Mask, Destination Port, IP Version. Display uses protoType_Mapv4 for IPv4/IPv6==? and protoType_Mapv6 for IPv6, but both branches index tmp['protoType'] (JS ignores stored protoTypeV6 on render). For IPv4 entries with sipEnd!='0.0.0.0' (or dipEnd!='0.0.0.0') it shows a range and blanks the mask cell; for IPv6 entries with sip6End!='::' displays range and uses sip6PrefixLen/dip6PrefixLen in mask column. Page uses unusual $(document.ready).ready(...) init binding; calls Auto_Page_generate(ipPort_Filter_Page,'250px'), ipPort_Filter_Page_init(), Global_click_monitoring_2(). FMask_init global on load and after each add dialog. Accessible admin only (User_Sidebar omits sec_port).

## `sec_login` — Login Privilege

Control JS: `Login_Privilege_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/acc_post_init` — keyvalue_lines
- `GET boaform/getASPdata/initAccIpList` — keyvalue_lines
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `port_control_save` | Save Login Privilege Port Control Settings (Telnet/FTP/HTTP/HTTPS/SSH/TFTP/Ping) | `POST boaform/getASPdata/formAcc` | no | l_telnet, w_telnet, w_telnet_port, w_telnet_ip1, w_telnet_ip2, w_telnet_ip, l_ftp, w_ftp, +31 |
| `acc_ip_delete` | Delete Remote Host (Account IP) Entry | `POST boaform/getASPdata/addAccIP` | YES | addMoreAccIP, action_accip, Acc_IP, Acc_IP_Mask, Acc_type |
| `acc_ip_add` | Add Remote Host (Account IP) Entry (dialog) | `POST boaform/getASPdata/addAccIP` | no | addMoreAccIP, action_accip, Acc_type, Acc_IP, Acc_IP_Mask, acc_ftp, acc_https, acc_icmp, +4 |
| `acc_ip_edit` | Edit Remote Host (Account IP) Entry (dialog) | `POST boaform/getASPdata/addAccIP` | no | addMoreAccIP, action_accip, Acc_type, Acc_IP, Acc_IP_Mask, acc_ftp, acc_https, acc_icmp, +4 |

Notes: Two cards rendered dynamically: #port_control (title 'Login Privilege') with service tab buttons #Telnet_Ctrl/#Ftp_Ctrl/#Http_Ctrl/#Https_Ctrl/#SSH_Ctrl/#Tftp_Ctrl/#Ping_Ctrl, settings divs #Telnet_setting_div etc inside manual <form id='Port_Ctrl_form' action='/boaform/getASPdata/formAcc' method='POST' name='PortControl'>, and #port_control_submit_Table/#port_control_submit button outside the form; and #IP_LIST_PAGE_ROW (title LANG_ACC_IP_LIST='Romote Host List') built by ACC_IP_LIST_INIT and shown only when PC_PM.addMoreAccIP.val()=='1' (login_pri_click end; live export ADD_MORE_ACC_IP=0 hides it, but initAccIpList/custom_page GETs still run). login_pri_click() binds tab clicks to slideUp/slideDown service divs and #port_control_submit_Table; WAN switch click handlers show/hide port/ip rows (CSS only, no disabling) and default ports when enabling WAN and port=='0' (telnet 23, ftp 21, https 443, ssh 22; http has no default set; tftp/ping have no port). Initial calls: $('#Ping_Ctrl').click() opens Ping tab; $('#Show_rules').click() and #Add_rule/#Show_rules handlers target elements not present on this page (no-op); #lan_icmp attr checked/disabled calls are no-ops because the lan_icmp switch row is commented out in JS. Hidden addMoreAccIP inputs exist in card #port_control (outside form), ACC_IP_Form, and both dialogs; all populated from acc_post_init's addMoreAccIP value. Login_Privilege_control.js is admin-only (User_Sidebar omits sec_login). live JS uses sji_checkvip for remote host IP validation; reference fw snapshot uses sji_checkip.

## `stat_index` — Device Info

Control JS: `index_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/dev_basic_info` — keyvalue_lines
- `GET boaform/getASPdata/dev_resource_info` — keyvalue_lines
- `GET boaform/getASPdata/Quick_Guide_init` — keyvalue_lines
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `open_quick_guide` | Start Quick Guide | `GET boaform/getASPdata/Quick_Guide_init` | no |  |
| `quick_guide_form_submit` | Quick Guide - Save PPPoE + Wi-Fi config (Submit) | `POST boaform/getASPdata/form_Quick_Guide` | YES | wifi_name_2, wifi_password, wifi_password2, wifi_name_5, encodePppUserName, encodePppPassword |

Notes: Page title/sidebar id from Sidebar_init.js: js index_control.js, key LANG_DEVICE_INFO='Device Info', id stat_index; present in both Admin_Sidebar (also used by subadmin page_priv=2) and User_Sidebar (page_priv=0). Control JS is loaded dynamically by global_control.js load_js_page(). document.ready on index calls dev_basic_info(), dev_resource_info(), then if is_Guide_Page_ready() calls Guide_Button(). dev_basic_info() builds horizontal? vertical table (direction 1) under LANG_DEVICE_BASIC_INFO='Device Basic Info' with columns LANG_DEVICE_MODEL='Device model'(devModel), LANG_DEVICE_SN='Device SN'(devId), LANG_HARDWARE_VERSION='Hardware Version'(hdVer), LANG_FIRMWARE_VERSION='Firmware Version'(stVer), LANG_SERIAL_NO='PON S/N'(gpon_sn); if !g_page_cstmfun.CF_WEB_SHOW_UPTIME || =='1' it appends LANG_WEB_UPTIME='System Uptime'(web_uptime) via separate table_time_obj, else uses 5-column table. Live custom_page CF_WEB_SHOW_UPTIME=0 => live renders 5 columns without uptime. Reference fw copy of js/index_control.js differs: it always appends LANG_DEVICE_TOTAL_MEMORY/totalMem instead of table_time_obj; live file (analyzed here) has no totalMem. custom_Page_init() is defined in this file but commented out in document.ready and CUSTOM__PAGE is not defined anywhere loaded, so no custom page request/UI. Quick Guide overlay: #content-wrapper2 inserted after #wrapper; #wrapper hidden; #CTF animated. Tips: LANG_QUICK_GUIDE_TIPS1='If you don't know the PPPoE account and password, please contact your local Internet service provider.' and LANG_QUICK_GUIDE_TIPS2='If you are accessing the page via Wi-Fi, please refresh the page manually after submit.' Labels: LANG_QUICK_GUIDE='Quick Guide', LANG_START='Start', LANG_NEXT_STEP='Next Step', LANG_BACK='Back', wan_submit='Submit'. No other buttons/forms on this page.

## `stat_wan` — WAN Info

Control JS: `Status_WAN_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/listWanConfig` — keyvalue_lines
- `GET boaform/getASPdata/listWanConfigIpv6` — keyvalue_lines
- `GET boaform/getASPdata/get_pppoe_status` — keyvalue_lines
- `GET boaform/getASPdata/new_asp_voip_e8c_get` — keyvalue_lines
- `GET boaform/getASPdata/get_tr096_status` — keyvalue_lines
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

Notes: Page title/sidebar: js Status_WAN_control.js, key LANG_WAN_CONNECTION_INFO='WAN Info', id stat_wan; in both Admin_Sidebar (admin + subadmin) and User_Sidebar. Read-only display page: no forms, buttons, click handlers, or POST actions. Ready order: list_wan_v4(); list_wan_v6(); pppoe_info(); voip_info(); tr069_info(). Live firmware JS (analyzed) contains ONLY these 5 functions/5 GETs. The reference fw tree copy firmware-tree/more/.../js/Status_WAN_control.js has extra functions not present in live: dhcp_info() -> GET boaform/getASPdata/get_dhcp_status guarded by CF_WEB_DHCP_INFO (table LANG_DHCP_INFO with [LANG_WAN_INTERFACE,LANG_UPTIME] fields [name,uptime], origin dhcp_info), tr369_info() -> GET boaform/getASPdata/Network_TR369_lamtp_init (JSON with data.local_agent_mtp_list[], displays index/localagent_mtp_mqtt_reference or stomp_reference/localagent_mtp_status); do not call those on live. Also note table IDs/anchors: wan_v4_info_row, wan_v4_network_row, wan_v6_info_row, wan_v6_network_row, pppoe_info_row, voip_info_row, tr069_info_row; card append divs wan_v4_info_t, wan_v4_network_t, wan_v6_info_t, wan_v6_network_t, pppoe_info_t, voip_info_t, tr069_info_t; table CSS ids listWanv4_table, listWanv6_table, pppoe_info_table, VoIPCfg_table, tr069_info_table. get_nest_data_obj ignores malformed lines; table_generate escapes & < >.

## `stat_pon` — PON Info

Control JS: `Status_PON_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/ponGetStatus` — keyvalue_lines
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

Notes: Page title/sidebar: js Status_PON_control.js, key PON_INFO='PON Info', id stat_pon; in both Admin_Sidebar (admin + subadmin) and User_Sidebar. Read-only display page: no forms, buttons, click handlers, or POST actions. Live page_attr=56627201 has CF_WEB_PONMODE=1 so PON page appears in sidebar. table_generate escapes & < > in values; empty response still renders headers with blank values via check_undefined.

## `stat_user` — User Info

Control JS: `Status_Connected_User_control.js` · Access: admin, user

**Read endpoints**
- `GET boaform/getASPdata/wlStatus_parm` — keyvalue_lines
- `GET boaform/getASPdata/wirelessClientList` — keyvalue_lines
- `GET boaform/getASPdata/wirelessSendRecvInfo` — keyvalue_lines
- `GET boaform/getASPdata/get_lan_interface_info` — keyvalue_lines
- `GET boaform/getASPdata/E8BPktStatsList` — keyvalue_lines
- `GET boaform/getASPdata/E8BDhcpClientList` — keyvalue_lines
- `GET boaform/getASPdata/get_ESM_Page_data` — keyvalue_lines
- `GET boaform/getASPdata/get_ESM_State_data` — json
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

**Actions**

| Action | Title | Target | Destructive | Key fields |
|---|---|---|---|---|
| `esm_refresh` | Refresh EasyMesh device details | `GET boaform/getASPdata/get_ESM_Page_data` | no |  |

Notes: Page title/sidebar: js Status_Connected_User_control.js, key LANG_USER_INFO='User Info', id stat_user; in both Admin_Sidebar (admin + subadmin) and User_Sidebar. Read-only display page (except Refresh button and client-side EasyMesh node-detail popup). Ready order: if !g_page_attr.no_wlan -> wlan_intf(); connected_wlan_cli(); wlan_tx_rx_pac(); then lan_intf(); lan_tx_rx_pac(); dhcp_cli(); then if !g_page_attr.no_5G && !g_page_attr.no_wlan -> Mesh_List_init(). Card row ids: wlan_intf_row/#wlan_intf_t, connected_wlan_cli_row/#connected_wlan_cli_t, wlan_tx_rx_row/#wlan_tx_rx_t, lan_intf_row/#lan_intf_t, lan_tx_rx_row/#lan_tx_rx_t, dhcp_cli_row/#dhcp_cli_t, Mesh_List_row/#Mesh_List_Place. EasyMesh tree: builds nested <ul><li class='justhover'> with id 'mac'<mac_address>, text '<device_name>(<station_info.length>)'; clicking any li opens a flow_table_generate popup id ESM_INFO_LIST titled LANG_WLAN_EASY_MESH_DEVICE_DETAILS (width 900px, hieght typo 1000px) with Node information table (LANG_NODE_INFO; columns MAC ADDRESS, DEVICE_NAME, 'RSSI(dBm)', BAND) showing mac_address, device_name, minus100(child_rssi) if defined, child_band if defined, and Station Info table (LANG_WLAN_EASY_MESH_STA_INFO; columns MAC ADDRESS, 'RSSI(dBm)', BAND, 'Downlink', 'Uplink') from station_info[] using station_mac, minus100(station_rssi), convertBandStr(station_connected_band), station_downlink, station_uplink; no HTTP on click. Note live JS file lacks dhcpv6_cli()/Dhcpv6ClientList that exists in reference fw copy (reference adds LANG_ACTIVE_DHCPV6_CLIENTS table with fields ipv6Addr,duid,liveTime origin dhcpv6_cli); do not call Dhcpv6ClientList on live. Live page_attr: no_wlan=false (2.4G present), no_5G=true so EasyMesh skipped.

## `stat_catv` — CATV Status

Control JS: `Status_CATV_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/catvGetStatus` — keyvalue_lines
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

Notes: Page title/sidebar: js Status_CATV_control.js, key LANG_CATV_STATUS='CATV Status', id stat_catv; Admin_Sidebar only (admin + subadmin; not in User_Sidebar). Read-only display page: no forms, buttons, click handlers, or POST actions. Although hidden from live Admin sidebar by g_page_attr.no_catv (page_attr bit4=0), page JS is self-contained and calls catvGetStatus if loaded directly. Uses APG.new/APG.new_tbl helpers (Auto_Page_generate.js).

## `stat_wlan` — Wireless Performance

Control JS: `Status_Wireless_Performance_control.js` · Access: admin

**Read endpoints**
- `GET boaform/getASPdata/getWlanCliDetailInfo` — keyvalue_lines
- `GET boaform/getASPdata/getWlanChLoadInfo` — keyvalue_lines
- `GET boaform/getASPdata/custom_page` — keyvalue_lines

Notes: Page title/sidebar: js Status_Wireless_Performance_control.js, key LANG_WIRELESS_PERFORMANCE='Wireless Performance', id stat_wlan; Admin_Sidebar only (admin + subadmin; not in User_Sidebar). Read-only status/diagnostic display page (all buttons are client-side; only HTTP calls are the polling GETs). Live page_attr=56627201 has no_wlan_cli_mgm=true (bit7=0) and no_5G=true (bit1=0); proc_page_custom() removes sidebar links to this page and some 5G ch_load elements, but live control JS itself has no page_attr guard. Additional client-side controls: text input id=B_mac_filter name=mac_filter (label LANG_MAC_FILTER='Mac Filter', placeholder 'e.g: "xx:xx||xx:xx" '; no change handler; reflash loop parses filter.split('||') and includes MAC keys whose name contains any filter substring; when MAC list changes charts are reset/redrawn; empty filter matches all). IonRangeSlider #range_slider time window: init min0 max30 from30 from_min5 single prefix 'time range: ' postfix 's'; paused/static mode becomes double min0 max<last index> from0 to<max> min_interval2; limit_info_num() slices last N samples in live mode or index range in static mode. Chart library Morris.Line; charts: #sta_parm_chart_download_rate (Download Rate Kbps), upload_rate (Upload Rate Kbps), mcs_rx (MCS RX Rate Mbps), mcs_tx (MCS TX Rate Mbps), rssi (RSSI dBm), snr (SNR dB), #ch_load_wlan0 (Channel Load 5G), #ch_load_wlan1 (Channel Load 2.4G). On load: sta_connect_status() builds page and returns Page_map WP_STA_PM; WP_STA_PM.go_or_stop.val('1'); removes default handlers on .prefer_parm/#import_data/#derived_data; check_windows_size(); data_import_derived(); then is_ch_load_OK=check_is_ch_load_OK(); range_slider.init(); reflash_chart(). If #STA_CON_STATUS_ROW removed from DOM, reflash_chart clears timeout and stops. No destructive actions; no POST endpoints.

