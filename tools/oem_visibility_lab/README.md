# M_OEM Visibility Lab 0.4.3

A disposable ID7 app with two RHMI entry points: M_OEM Public (private:false) and M_OEM Private (private:true). Both use the same insertion placement, and the same runtime handling if the app manager supplies their entry points. Names, UUIDs and icons are distinct so the owner can recognize each.

With the car parked, install the lab through M_STORE, then photograph the installed applications menu before opening either tile. If the public tile exists, open it, return to the menu and photograph it again. Report whether the private tile appeared before or after opening the public tile. Remove the lab through the Store after testing. No OEM descriptors, provisioning, processes or permissions are modified. A donor SDK is linked on the unit; no proprietary SDK is distributed.

The test is inconclusive if neither tile appears, installation fails, or the public entry does not function. Even a hidden private entry does not establish that editing an existing OEM descriptor is safe.

Reference for app lifecycle and own-app ACL template: https://github.com/robertnisipeanu/mgu-store (Store application, GPL-3.0-or-later). RHMI field reference: https://github.com/Dante1243/dante-idrive-apps/blob/main/docs/rhmi-widgets.md.

Mock SDK tests are not physical MGU tests. M_OEM Probe 0.3.0 stays available separately.

## 0.4.2 packaging correction

Owner's physical 0.4.1 attempt failed before installation: Cannot read property 'forEach' of undefined; nothing changed. The source manifest omitted package.json files[], which deploy 0.8.47's oap_pack.js directly iterates. Add the required member list and gate publication on reproduction of the failure and successful complete linker build using the exact upstream deploy release and its synthetic donor. This is not a real BMW SDK or physical validation. Previous assets remain immutable; OEM applications remain unchanged.

## 0.4.3 startup correction

The owner reported that 0.4.2 installed but did not launch. Keep early entry execution until the app is initialized, resolve the own RHMI state by ID, isolate a failing private registration, notify the manager of foreground activation, and retry the own state directly if the entry open returns INVALID_UUID. Use the supported fast-start linker option and the ID7 title/list properties used by working apps. The existing public/private identities, icons and access permissions are unchanged. The new host tests execute the generated runner with a synthetic SDK as well as exercising lifecycle events. Physical launch remains unverified; test parked and report whether the public tile opens. No OEM apps are modified.
