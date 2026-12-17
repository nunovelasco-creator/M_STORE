# M_STORE_APP — HD launcher qualification

This staging branch prepares an independent fork of [robertnisipeanu/mgu-store](https://github.com/robertnisipeanu/mgu-store), GPL-3.0. Preserve upstream license and credits, app ID `robertn_store`, original UUIDs, title, source management, UI, and runtime dependencies. The only payload change is the approved 352 × 352 RGBA launcher icon. See plan.json for the pinned upstream and digest.

The original and adapted source archives are built with the upstream toolchain, tested with the original ID7 and ID8 release tests, and compared member by member. This workflow deliberately does not publish or modify the central Store catalog. The qualification package retains the original version and must not be installed as a replacement.

Create the independent GitHub fork before moving the overlay to it. Resolve updater source ownership and select a distinct monotonically increasing release version before publishing. Retain the upstream license and credits, and qualify each upstream refresh (12-hour discovery) while preserving the icon. Do not replace the updater, renderer or deploy tool merely to change a launcher icon.
