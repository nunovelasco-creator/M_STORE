# M_OEM Visibility Lab 0.4.0

A disposable ID7 app with two RHMI entry points: M_OEM Public (private:false) and M_OEM Private (private:true). Both use the same insertion placement, and the same runtime handling if the app manager supplies their entry points. Names, UUIDs and icons are distinct so the owner can recognize each.

With the car parked, install the lab through M_STORE, then photograph the installed applications menu before opening either tile. If the public tile exists, open it, return to the menu and photograph it again. Report whether the private tile appeared before or after opening the public tile. Remove the lab through the Store after testing. No OEM descriptors, provisioning, processes or permissions are modified. A donor SDK is linked on the unit; no proprietary SDK is distributed.

The test is inconclusive if neither tile appears, installation fails, or the public entry does not function. Even a hidden private entry does not establish that editing an existing OEM descriptor is safe.

Reference for app lifecycle and own-app ACL template: https://github.com/robertnisipeanu/mgu-store (Store application, GPL-3.0-or-later). RHMI field reference: https://github.com/Dante1243/dante-idrive-apps/blob/main/docs/rhmi-widgets.md.

Mock SDK tests are not physical MGU tests. M_OEM Probe 0.3.0 stays available separately.
