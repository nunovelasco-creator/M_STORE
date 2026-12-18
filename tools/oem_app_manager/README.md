# OEM App Manager — ID7 investigation

Status: read-only discovery. Version 0.1.0 was installed on the owner's ID7 G31 and reported 29/36 descriptors; the screen summary was truncated. Version 0.2.0 was subsequently installed on the same G31 and confirmed a single M Laptimer entry point without descriptor issues. Version 0.3.0 is a dry-run visibility experiment, not an actual visibility mutation or standalone GUI.

M_STORE is a catalog source; the on-unit Store UI is maintained in [mgu-store](https://github.com/robertnisipeanu/mgu-store). A catalog change alone cannot alter the BMW launcher.

## Discovery

The upstream [installed registry reader](https://github.com/robertnisipeanu/mgu-store/blob/83185d5a3143f6ea28a81d9814ce6660f49b25db/native/mgu-updater/go/installed.go) and [configuration](https://github.com/robertnisipeanu/mgu-store/blob/83185d5a3143f6ea28a81d9814ce6660f49b25db/native/mgu-updater/updater.conf) describe the OAP registry, user directories, RHMI descriptors and local-package marker. They do not establish a supported OEM tile-only visibility setter.

Run inventory.js using the head unit's Node executable via SSH with the vehicle stationary. Default root: /var/opt/public/oap; MainApp UID: 12201. Pass verified alternate values as positional arguments if needed. The output is a bounded metadata report (IDs, versions, RHMI entry points and descriptor hashes, selected provisioning flags); no VIN, credentials or full registry records are exported. An absent local marker does not establish OEM origin; visibility is always unknown until independently verified. An incomplete report exits with status 2. OEM applications outside this registry may be missing.

## Version 0.2.0

Install or update through M_STORE with the vehicle stationary. Open the installed tool details and photograph the compact RO summary with the M Laptimer result and unresolved IDs. The full local report remains at /var/opt/m-oem-probe/inventory.json (root only), with independently collected package errors, alternate descriptor locations, conflicts and localized title candidates. No network upload, background service or launcher change.

The upstream [Store code](https://github.com/robertnisipeanu/mgu-store/blob/83185d5a3143f6ea28a81d9814ce6660f49b25db/apps/robertn_store/src/store.js) calls setAvailability on its own manager-provided entry point. Its [manifest](https://github.com/robertnisipeanu/mgu-store/blob/83185d5a3143f6ea28a81d9814ce6660f49b25db/apps/robertn_store/package/manifest.json) scopes PrivateEntryPoint methods to its own user ID. This is not evidence that arbitrary OEM tile changes are supported or presentation-only.

## Version 0.3.0

The [RHMI widget reference](https://github.com/Dante1243/dante-idrive-apps/blob/main/docs/rhmi-widgets.md) documents a public entry point with private:false. The inverse on an OEM app is not established by that documentation. The probe reads the real field and compares the values used by local applications. It simulates setting private:true on a copy of the M Laptimer descriptor in memory, verifies the inverse and records the original descriptor hash and entry UUID. It rejects missing identity, ambiguity, invalid UUID or unsupported private values. The Store displays the concise result. No OEM descriptors, provisioning, processes or permissions are modified. A successful simulation is not evidence that the launcher hides an icon; that requires an actual controlled test, ideally first on a disposable local app with identical registration behavior.

## Implementation gates

1. Map each observed tile to an exact installed application identity and entry point on the owner's ID7 firmware. Record firmware version and verify the source of every candidate.
2. Identify a presentation-only API or independently verify a narrowly scoped launcher filter. Never toggle provisioning enabled/allowed, unregister apps, change signed resources, disable services or modify backend reporting.
3. Default all entries to unchanged. Protect emergency/assistance, required legal information and any unverified identity. Reject missing or changed descriptor hashes, unknown firmware and ambiguous mappings.
4. Implement a separate reversible adapter with atomic preferences, validated per-entry selections and reset to original visibility. No root modification until the adapter has been reviewed and the original state can be restored.
5. Integrate the UI into a separately maintained Store client fork or supported extension; no replacement of the production Store or catalog without validation.
6. Verify on the physical ID7: selected tiles only, normal OEM services and other apps, restore, reboot, software update behavior and regression. Do not trigger an emergency call as a test.

No change to the production catalog, frozen M_Tube Alpha 3, dependency qualification or application packages is part of this discovery candidate.
