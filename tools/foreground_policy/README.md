# Foreground-only CPU 20 — private candidate

Owner-approved scope: retain M_Redline, M_LED and the frozen M_Tube unchanged.
Other M-branded applications should run only when opened; cap their OAP CPU budget
at 20 (never increase an existing smaller cap). This is a package resource setting,
not a promise of 20% aggregate system CPU.

The candidate builder verifies the exact catalog artifact's size and SHA-256,
makes a patch-version candidate, removes the autostart declaration and home-screen
widgets (which could otherwise start the app), retains the existing app ID and all
vehicle-related application code, and requests normal MainApp inactivity when the
whole RHMI stack closes. Internal screen changes are debounced and reopening
cancels a pending retirement. No process.exit, signal, SDK replacement, or forced
kill is introduced. An OEM lab package already below the threshold is verified
without rewriting it. The external Maps on cluster service and shared tools are
not changed: the renderer and map services can be needed by the excluded apps.

M_Cockpit Plus and M_Vision are not distributed in the current catalog. Apply the
same rule to future candidates before either is delivered; do not publish them
from this branch. Existing auto-start preferences in the app are not relied upon.
Widgets are intentionally removed to comply with foreground-only operation.

## Required physical gate

The SDK must honor registerInactive and issue its normal shutdown callback.
A host fixture is not proof of this on the MGU. The branch must never publish to
the live catalog automatically. On a parked MGU, test cold boot, opening,
settings/navigation transitions, home/menu exit, reopening, CPU and process
presence after exit, and any application-specific cleanup before accepting each
candidate. If the process persists or action continues, reject that package and
implement app-specific cancellation; never force termination to simulate success.
For M_Engine, verify original vehicle-side cleanup and do not alter its safety
guards or vehicle commands. For M_System, explicitly verify the recording stops
and saves on normal shutdown.

Run `python -m unittest discover -s tests -p test_foreground_cpu20.py`
and `node tests/test_foreground_lifecycle.js`. The branch-only workflow downloads
immutable packages, checks the exact transformed archives and syntax, and uploads
a private Actions artifact. There is no catalog update or live publication.

Before merging or later upstream updates, add a mandatory release qualification
gate so the owner policy cannot be silently reverted. Candidate patch versions
are provisional and must be rebased against then-current catalog entries.
