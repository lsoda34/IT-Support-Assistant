"""Decision cards. A failed check selects the first applicable guidance."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    area: str
    title: str
    owner: str
    checks: tuple[tuple[str, str], ...]


CASES = (
    Scenario("Network", "No wired connectivity", "Network operations", (
        ("Other desks are online.", "Check the outage board and report the affected area."),
        ("The Ethernet link indicator is lit.", "Inspect cable seating and ask for a tested patch lead."),
        ("The adapter has an expected address.", "Compare the assigned subnet with the site plan. Flag a missing lease."),
        ("The approved site gateway is reachable.", "Record gateway status and request a VLAN or routing review."),
    )),
    Scenario("Network", "Website name fails", "DNS support", (
        ("More than one approved site opens.", "Check general connectivity before investigating a name."),
        ("The requested host name is spelled correctly.", "Use the approved bookmark and retry."),
        ("An approved comparison device resolves this name.", "Report a shared name resolution issue with the failure time."),
        ("Local resolver settings match site policy.", "Request review of the resolver assignment. Leave DNS settings intact."),
    )),
    Scenario("Network", "Intermittent Wi-Fi", "Wireless operations", (
        ("The expected site network is selected.", "Confirm the approved network with the site team."),
        ("Signal is stable near the work area.", "Compare signal at a second approved location."),
        ("Other nearby devices stay connected.", "Record the affected zone and times for access point review."),
        ("The adapter stays present during a drop.", "Record adapter status and request device diagnostics."),
    )),
    Scenario("Windows", "Application will not open", "Application support", (
        ("The user can open other applications.", "Compare a second app under the same profile and route shared launch failures to endpoint support."),
        ("The application is approved for this user.", "Ask the service desk to compare the app assignment with the approved role before provisioning."),
        ("Free space meets the application requirement.", "Request a storage review before retrying."),
        ("No policy block appears at launch.", "Escalate the policy message without bypassing it."),
    )),
    Scenario("Windows", "Slow workstation", "Endpoint support", (
        ("The delay affects only this workstation.", "Compare service health across affected users."),
        ("System drive headroom meets site policy.", "Review storage use with the device owner."),
        ("Task Manager shows no sustained saturation.", "Record the busy resource and application for review."),
        ("No pending maintenance is reported.", "Arrange an approved maintenance window."),
    )),
    Scenario("Windows", "Second display is blank", "Desktop support", (
        ("The monitor shows its own menu.", "Check the power indicator and request monitor support."),
        ("The selected input matches the cable.", "Ask the user to confirm the correct source."),
        ("The cable and dock are seated.", "Check visible connections before requesting a cable swap."),
        ("Windows lists both displays.", "Give desktop support the dock status and detected monitor count for a known-good path test."),
    )),
    Scenario("Printers", "Print queue stalled", "Print services", (
        ("The selected queue matches the printer.", "Confirm the intended queue before submitting another job."),
        ("The device panel shows ready.", "Resolve the displayed condition using the operator guide."),
        ("Other jobs on this queue complete.", "Compare server queue status with the printer panel."),
        ("The local spooler is running.", "Report the service state. Do not restart shared services."),
    )),
    Scenario("Printers", "Network printer offline", "Print services", (
        ("Printer power and link indicators are on.", "Check the visible network and power leads."),
        ("The panel address matches the inventory.", "Request review of the assigned address or reservation."),
        ("Other users can reach this printer.", "Record the scope for network and printer support."),
        ("The intended queue is available locally.", "Ask the service desk to review the printer assignment."),
    )),
    Scenario("Printers", "Faded output", "Printer maintenance", (
        ("Paper meets the model specification.", "Check approved media and the tray label."),
        ("Supply levels show no warning.", "Request a compatible replacement supply."),
        ("The existing device test page is clear.", "Refer the device output sample for hardware review."),
        ("The job uses the normal quality preset.", "Ask the user to review the selected print preset."),
    )),
    Scenario("IP cameras", "Camera feed unavailable", "CCTV support", (
        ("Other channels display normally.", "Check shared recorder status and incident notices."),
        ("Power and link indicators are active.", "Ask site support to review the camera power path."),
        ("The camera address matches the register.", "Have the network owner reconcile the reservation and recorder endpoint before changing either."),
        ("The recorder reports the channel online.", "Give the recorder owner the error class to compare channel protocol and endpoint with the asset record."),
    )),
    Scenario("IP cameras", "Suspected IP conflict", "Network / CCTV", (
        ("Only the reported channels are affected.", "Review wider recorder availability first."),
        ("Each camera has a unique inventory address.", "Ask the network owner to validate the duplicate allocation."),
        ("The recorded device identity matches inventory.", "Have the network owner reconcile the switch mapping with the asset register before reassigning an address."),
        ("Recorder status remains stable.", "Provide a timeline of channel drops. Avoid changing addresses."),
    )),
    Scenario("IP cameras", "Recording gap", "CCTV support", (
        ("Live status is available.", "Report connectivity status before reviewing retention."),
        ("Recorder time and zone match the site.", "Document clock offset for an authorized time review."),
        ("The schedule covers the reported period.", "Check retention and scheduling policy with the owner."),
        ("Recorder storage reports healthy.", "Escalate storage warnings immediately. Preserve recordings."),
    )),
    Scenario("Attendance", "Clock events missing", "Attendance support", (
        ("The terminal shows normal operation.", "Report device status to the site owner."),
        ("Device time matches the site clock.", "Flag a time mismatch before reconciling records."),
        ("The terminal shows a recent sync.", "Ask the owner to check the synchronization service."),
        ("The report includes the intended shift.", "Confirm shift and date filters with the report owner."),
    )),
    Scenario("Attendance", "Terminal offline", "Site systems", (
        ("The display and power indicator are on.", "Ask site support to inspect the power supply."),
        ("The terminal network link is active.", "Check the visible cable and port indicator."),
        ("Its address matches the approved register.", "Flag inconsistent addressing to the network team."),
        ("The management console shows recent contact.", "Compare last heartbeat and last sync error with the expected polling cycle and refer missed cycles to site systems."),
    )),
    Scenario("Attendance", "Recognition fails", "Authorized HR support", (
        ("Other authorized users can check in.", "Report the broader issue and use the approved fallback process."),
        ("The reader surface appears unobstructed.", "Follow the vendor-approved care procedure."),
        ("The owner confirms enrollment is current.", "Refer enrollment verification to authorized HR staff."),
        ("The issue is limited to one terminal.", "Ask HR to review eligibility. Never collect a fingerprint here."),
    )),
)
