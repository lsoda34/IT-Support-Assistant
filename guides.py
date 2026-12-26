"""Scenario playbooks. Commands are display-only, never sent to a shell."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Guide:
    causes: str
    steps: tuple[str, ...]
    verify: str
    escalate: str
    commands: tuple[str, ...]


# Each command has an interpretation and a limit. Only local, read-only queries.
COMMANDS = {
    "ip": ("CMD", "ipconfig /all", "Find the active adapter. Compare address, mask, gateway and DNS with the approved plan. A lease alone does not prove reachability."),
    "link": ("PowerShell", "Get-NetAdapter | Select-Object Status, LinkSpeed", "Look for Up on the connected interface. A negotiated rate does not establish routing."),
    "dns": ("PowerShell", "Get-DnsClientServerAddress", "Compare the active interface resolver list with policy. VPN interfaces may differ."),
    "wifi": ("CMD", "netsh wlan show interfaces", "Compare connection state and signal across two samples. Respect location restrictions if denied."),
    "disk": ("PowerShell", "Get-PSDrive -PSProvider FileSystem | Select-Object Name,Free", "Compare the Windows volume free bytes with the required minimum. A blank value is unknown."),
    "task": ("CMD", "tasklist", "Compare running image names before and after launch. A running process may still be unresponsive."),
    "monitor": ("PowerShell", "Get-PnpDevice -PresentOnly -Class Monitor | Select-Object Status,Class", "Count present monitors and inspect status. A dock or virtual display can affect counts."),
    "display": ("CMD", "pnputil /enum-devices /connected /class Monitor", "On supported Windows builds compare connected monitor entries to Settings. Enumeration does not prove picture quality."),
    "spool": ("CMD", "sc.exe query Spooler", "RUNNING means the local service is active. It does not prove the printer is online."),
    "print": ("PowerShell", "Get-Printer | Select-Object Name,PrinterStatus", "Compare the installed queue and reported state with the panel. A stale status needs corroboration."),
    "clock": ("PowerShell", "Get-Date -Format o", "Read local time with UTC offset. Compare with the trusted site clock before checking device timestamps."),
    "zone": ("CMD", "tzutil /g", "Read the workstation zone ID. The recorder or terminal may use another zone."),
    "neighbor": ("PowerShell", "Get-NetNeighbor -AddressFamily IPv4", "On the same segment, compare recent neighbor entries privately with inventory. Stale, absent or routed entries do not establish a conflict."),
    "route": ("CMD", "route print -4", "Compare the local route and gateway with the approved console subnet plan. This cannot confirm remote device health."),
    "net": ("PowerShell", "Get-NetIPConfiguration", "Check the console adapter and gateway against its site plan. This shows the workstation, not the terminal.")
}

ACCESS = {
    "Network": "Standard user and approved site plan. Network changes require the network owner.",
    "Windows": "Standard user. Administrator or endpoint team required for drivers, policies and system changes.",
    "Printers": "Own queue and permitted panel access. Administrator required for service changes or driver installation.",
    "IP cameras": "Authorized CCTV status viewer only. Network or recorder administrator handles configuration. Never export footage.",
    "Attendance": "Authorized operator for status only. HR controls enrollment and records. Never capture biometric or personal data."
}

PROBES = {"Network": ("IPv4 loopback",), "Windows": ("Drive space",),
          "Printers": ("Print spooler",), "IP cameras": (), "Attendance": ()}

GUIDES = {
"No wired connectivity": Guide("Patch lead, switch port, lease or upstream outage.", (
    "Compare one adjacent desk on the same service with the outage board.",
    "Inspect both cable ends and the link lamp without unplugging equipment.",
    "Compare the active adapter lease and subnet with the approved network plan.",
    "Use the site's approved gateway health check. Leave pending if probes are blocked."),
    "Open the original internal service twice over the wired path and confirm a stable link.",
    "Multiple desks fail, no link with a tested lead, or the gateway remains unavailable.", ("ip","link")),
"Website name fails": Guide("Typo, resolver assignment, missing DNS record or wider outage.", (
    "Open two unrelated approved bookmarks on the same connection.",
    "Compare the exact host spelling with the published internal link.",
    "Have a peer on the same network check the name using the approved resolver.",
    "Compare the active DNS list with site policy, including VPN requirements."),
    "Retry the original bookmark and confirm the intended page loads without a certificate warning.",
    "Several clients fail on the same name or resolver policy differs.", ("ip","dns")),
"Intermittent Wi-Fi": Guide("Coverage, roaming, congestion or adapter instability.", (
    "Compare the selected network with the site list. Avoid lookalike names.",
    "Sample signal at the desk twice and compare with another approved area.",
    "Compare disconnect times on a nearby device without collecting identifiers.",
    "Watch adapter status during a drop and distinguish missing from disconnected."),
    "Repeat the interrupted task at the original desk for the previous failure interval.",
    "Drops recur in the same zone or the adapter disappears.", ("wifi","link")),
"Application will not open": Guide("Entitlement, policy block, storage pressure or failed startup.", (
    "Open a second approved app under the same sign-in to establish scope.",
    "Compare the assigned application list with the approved software catalog.",
    "Compare free bytes on the install volume with the vendor requirement.",
    "Launch once from the approved shortcut and record any policy code, without bypassing it."),
    "Reopen the approved application and load a non-sensitive sample document.",
    "Policy denial, missing entitlement or a repeated launch error.", ("task","disk")),
"Slow workstation": Guide("Resource contention, low free space or a shared service delay.", (
    "Time the same harmless operation on a peer machine using comparable data.",
    "Compare system volume free space with the support threshold.",
    "Watch CPU, memory and disk in Task Manager during two runs. Note sustained peaks.",
    "Read Windows Update status for pending restart or ongoing maintenance."),
    "Repeat the same workload twice and compare elapsed time with the agreed baseline.",
    "Saturation persists, storage alerts appear or several users report the same delay.", ("disk","task")),
"Second display is blank": Guide("Power, incorrect input, dock connection or display detection.", (
    "Open the monitor's own menu to separate panel power from signal.",
    "Trace the visible cable label to the source shown on the panel.",
    "Inspect the dock indicator and connectors without disrupting active work.",
    "Compare the display diagram in Settings with present monitor entries."),
    "Confirm a test window is visible on the second screen after the approved correction.",
    "No monitor menu, damaged connector or absent display on a known-good path.", ("display","monitor")),
"Print queue stalled": Guide("Wrong queue, panel error, shared backlog or stopped spooler.", (
    "Compare the chosen queue with the asset label in the print directory.",
    "Read the printer panel for paper, supply or door warnings.",
    "Check whether queue counts decrease without opening other users' jobs.",
    "Check local spooler state. Do not clear the queue or restart services."),
    "With permission print one harmless page. Confirm it leaves the queue and arrives once.",
    "Shared queue stops draining, spooler stops or a panel error persists.", ("spool","print")),
"Network printer offline": Guide("Link loss, changed address or missing queue assignment.", (
    "Compare the panel and link indicators with the device guide.",
    "Read the panel address privately and compare it with the approved reservation.",
    "Ask another authorized workstation owner to read the same queue status.",
    "Compare installed queue names against the printer directory."),
    "Confirm Ready on both panel and queue, then verify a permitted test page arrives.",
    "Inventory mismatch, multiple affected clients or unavailable queue.", ("print","ip")),
"Faded output": Guide("Incorrect media, exhausted supply, print engine or draft preset.", (
    "Compare the tray label and loaded paper with the model's supported media.",
    "Read supply warnings on the panel without opening the printer.",
    "Compare an existing internal test page with a non-sensitive application sample.",
    "Inspect the selected job preset for economy mode without changing defaults."),
    "Compare the same test pattern with a known-good sample under the same lighting.",
    "Internal test page remains faded or the panel reports a maintenance fault.", ("print","spool")),
"Camera feed unavailable": Guide("Shared recorder outage, power loss, address drift or channel mismatch.", (
    "Compare channel status indicators in the authorized recorder console.",
    "Ask site support to compare PoE and link status with the port register.",
    "Compare the channel endpoint with the approved camera asset record.",
    "Read the channel status and last error class without attempting sign-in changes."),
    "Observe Online through two refreshes and confirm the authorized viewer receives current frames.",
    "Multiple channels drop, PoE is absent or a channel reports authentication failure.", ("route","net")),
"Suspected IP conflict": Guide("Duplicate allocation, stale inventory, recent replacement or a link flap.", (
    "Compare channel drop times with recorder-wide outage events.",
    "Look for repeated allocations in the same subnet in the authorized inventory.",
    "Compare the expected camera identity with the recorder and current switch mapping via the network owner.",
    "Compare two status refreshes and the event history across the reported drop interval."),
    "After owner correction, verify unique assignments and stable channel identities through the prior failure interval.",
    "Conflicting identities, repeated drops or incomplete inventory. A cache entry alone is insufficient.", ("neighbor","ip")),
"Recording gap": Guide("Clock offset, recording schedule, retention or storage alarm.", (
    "Check live channel health separately from historical recording status.",
    "Compare recorder time and zone with the site reference for the incident date.",
    "Compare recording mode and retention window with the missing period.",
    "Read disk and recording alarm panels. Preserve existing data."),
    "Have the owner verify a new permitted interval in the recording index. Track any historic loss separately.",
    "Any storage alarm, evidence risk or unexplained gap requires immediate owner review.", ("clock","zone")),
"Clock events missing": Guide("Clock drift, stale synchronization, report filter or import backlog.", (
    "Read terminal health and event counters without opening individual records.",
    "Compare the terminal clock and zone to the authorized site reference.",
    "Compare last successful sync with the expected import cycle.",
    "Have HR check shift boundaries, overnight dates and report filters."),
    "Ask HR to confirm an approved test event appears once in the correct shift after sync.",
    "Sync misses a cycle, payroll cutoff is near or HR reports a remaining discrepancy.", ("clock","zone")),
"Terminal offline": Guide("Power loss, disconnected link, network mismatch or sync failure.", (
    "Check visible power and display state against the terminal guide.",
    "Have site support confirm the link light on the assigned port.",
    "Compare the terminal network summary with its authorized inventory entry.",
    "Compare last heartbeat with the expected polling interval in the console."),
    "Confirm two fresh heartbeats and a successful authorized synchronization.",
    "Link remains down, address differs or two polling intervals pass without contact.", ("route","net")),
"Recognition fails": Guide("Reader obstruction, enrollment state, terminal fault or eligibility.", (
    "Ask HR whether aggregate check-ins continue without collecting identities.",
    "Visually inspect the reader for an obstruction. Do not collect samples.",
    "Ask HR for a yes/no enrollment status through the approved channel.",
    "Have HR compare the outcome on another authorized terminal under site policy."),
    "Ask HR to confirm a successful normal check-in or document fallback as pending.",
    "Repeated rejection, reader damage or enrollment questions go to HR. No retries beyond policy.", ("zone","clock"))
}
