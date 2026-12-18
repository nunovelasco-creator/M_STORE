# M_STORE — Central BMW MGU application catalog

<!-- M-DOCS:BEGIN -->
## Current status

> Automatically generated from source, releases and catalog. This does not imply physical MGU validation. The descriptive sections below preserve project history.

- **Latest change on main:** [719b41b5](https://github.com/nunovelasco-creator/M_STORE/commit/719b41b5ff303ff7aa99a533ac0ac495713329d9) — 2026-12-18
- **Code and history:** [Commits](https://github.com/nunovelasco-creator/M_STORE/commits/main) · [Releases](https://github.com/nunovelasco-creator/M_STORE/releases) · [Tests / Actions](https://github.com/nunovelasco-creator/M_STORE/actions)

### M_STORE catalog — published status

| Application / component | Version | Status |
|---|---|---|
| Cluster renderer | 2.9.11 | Dependency |
| Cockpit+ FullView Companion | 1.1.0 | Dependency |
| M&#95;Tube Player | 1.2.0 | Dependency |
| M&#95;Tube SABR Player 1.0 | 1.0.0 | Dependency |
| Maps on cluster | 2.9.8 | Dependency |
| M&#95;Cluster | 0.19.15 | Available in catalog |
| M&#95;edrive | 2.11.31 | Available in catalog |
| M&#95;Tube | 2.0.5 | Available in catalog |
| M&#95;Rline Diag | 2.1.38 | Available in catalog |
| Maps on cluster | 0.7.1 | Available in catalog |
| M&#95;Service | 1.7.14 | Available in catalog |
| M&#95;WarmUp | 1.12.17 | Available in catalog |
| M&#95;OEM Probe | 0.3.0 | Dependency |
| M&#95;OEM Visibility Lab | 0.4.3 | Available in catalog |
| M&#95;HEALT | 2.28.23 | Experimental — physical validation pending |
| M&#95;Scanner | 2.15.20 | Experimental — physical validation pending |
| mgu-deploy | 0.8.47 | Dependency |
| mgu-python | 1.0.3 | Dependency |
| idrive7-renderd | 2.1.19 | Dependency |
| mgu-inputgate | 1.2.2 | Dependency |
| M&#95;Dyno | 1.7.6 | Available in catalog |
| M&#95;LED | 2.8.20 | Available in catalog |
| M&#95;signals | 1.2.24 | Available in catalog |
| M&#95;Transmition | 1.5.25 | Available in catalog |
| M&#95;Engine | 0.9.31 | Available in catalog |
| M&#95;System | 1.0.13 | Available in catalog |
| M&#95;Vision AI | — | Preparing release package |
| M&#95;Cockpit Plus | — | Withdrawn — V2.0 validation pending |

[JSON catalog](catalog.json) · [Sync status](status.json) · [Upstream policy](UPSTREAM_POLICY.md) · [Installation channel](https://github.com/nunovelasco-creator/M_STORE/releases/tag/catalog)

### Recent changes

- [719b41b5](https://github.com/nunovelasco-creator/M_STORE/commit/719b41b5ff303ff7aa99a533ac0ac495713329d9) · 2026-12-18 — Freeze owner-approved M&#95;Tube 2.0.5 final distribution without changing package bytes
- [b2dae7e7](https://github.com/nunovelasco-creator/M_STORE/commit/b2dae7e79577132304b96f367ba92903cdb362ae) · 2026-12-18 — Point both Store channels to the original qualified M&#95;System CPU Log archive
- [2ed97de1](https://github.com/nunovelasco-creator/M_STORE/commit/2ed97de1f099949c50d0de423665ee78cb9ccd0c) · 2026-12-18 — Publish the qualified M&#95;System update without changing other release entries
- [c8f54c7b](https://github.com/nunovelasco-creator/M_STORE/commit/c8f54c7b6521f0523b446a9f2257169f500b9559) · 2026-12-18 — Qualify M&#95;System 1.0.13 in the existing Store channel
- [d4b91a27](https://github.com/nunovelasco-creator/M_STORE/commit/d4b91a27e0375507952ec406d05e91301e0e27ea) · 2026-12-18 — Publish M&#95;Rline Diag 2.1.38 experimental &#40;verified&#41;
- [77d33ad5](https://github.com/nunovelasco-creator/M_STORE/commit/77d33ad53b85914840cdc282b63f726ddb13bfa5) · 2026-12-18 — Qualify and publish M&#95;Rline Diag 2.1.38 in the existing Store channel
- [15493fa6](https://github.com/nunovelasco-creator/M_STORE/commit/15493fa6c4c362fe2b4471906b7f502ad8164290) · 2026-12-18 — Publish M&#95;Rline Diag 2.1.38 test update in M&#95;STORE
- [f628b85b](https://github.com/nunovelasco-creator/M_STORE/commit/f628b85ba589eb363dcd7b5f9e5cf2003fee74c0) · 2026-12-18 — Publish M&#95;Rline Diag 2.1.37 experimental &#40;verified&#41;

<!-- M-DOCS:END -->

## Installation

Add the following HTTPS catalog to the MGU Store:

```
https://raw.githubusercontent.com/nunovelasco-creator/M_STORE/main/catalog.json
```

Alternatively use the GitHub Releases source `nunovelasco-creator/M_STORE` and its floating [catalog release](https://github.com/nunovelasco-creator/M_STORE/releases/tag/catalog). See [MGU Store publishing format](https://github.com/robertnisipeanu/mgu-store/blob/main/docs/PUBLISHING.md). The live catalog and sync status are authoritative.

## Application repositories

| Application | Original project / purpose | Distribution |
|---|---|---|
| [M_Tube](https://github.com/nunovelasco-creator/M_Tube) | Independent multimedia application | Final stable 2.0.5 only |
| [M_Redline](https://github.com/nunovelasco-creator/M_Redline) | Redline / HUD tachometer | Catalog |
| [M_eDRIVE](https://github.com/nunovelasco-creator/M_eDRIVE) | eDrive / electric range and battery | Catalog |
| [M_Scanner](https://github.com/nunovelasco-creator/M_FaultScanner) | Fault Scanner (formerly M_FaultScanner) | Experimental; rebrand enters catalog after package qualification |
| [M_HEALT](https://github.com/nunovelasco-creator/M_Healt) | M Vitals | Experimental |
| [M_WarmUp](https://github.com/nunovelasco-creator/M_WarmUp) | Warm-Up | Catalog |
| [M_Service](https://github.com/nunovelasco-creator/M_Service) | Service / CBS | Catalog |
| [M_Cluster](https://github.com/nunovelasco-creator/M_Cluster) | Cluster Themes | Catalog |
| [M_Dyno](https://github.com/nunovelasco-creator/M_Dyno) | Virtual Dyno | Pending qualification |
| [M_signals](https://github.com/nunovelasco-creator/M_signals) | Live Data | Blocked by runtime review |
| [M_LED](https://github.com/nunovelasco-creator/M_Led) | Ambient Config | Registered source; package pending |
| [M_Vision AI](https://github.com/nunovelasco-creator/M_Vision-AI-) | ADAS research | Package pending |
| [M_Cockpit Plus](https://github.com/nunovelasco-creator/M_Cockpit-Plus) | Cockpit+ | Withdrawn; V2.0 private validation pending |
| [M_Hub](https://github.com/nunovelasco-creator/M_Hub) | Windows application manager | Not an MGU app |

The distribution column is a snapshot as of 2026-12-17; consult the generated catalog above for current versions.

## M_Tube — frozen distribution baseline

**M_Tube (2.0.5)** is the final stable edition approved by the owner on 2026-12-18, formerly V2.0 Alpha 3. The exact already-distributed package and launcher are frozen; no rebuilding or automatic changes are authorized. Installation ID: `m_tube_v2` (ID7). M_Tube Player 1.2.0 and M_Tube SABR Player 1.0 remain pinned. V1.7.3, V1.7.3 G, V1.6.11 PCM and V2.0G Alpha 3 are withdrawn from the catalog; source and release history are preserved. The approved versions and SHA-256 hashes are pinned in [sources.json](sources.json). Do not reintroduce withdrawn variants or replace the baseline without explicit owner approval. The owner's stability approval is not an independent physical compatibility certification.

## Upstream attribution and maintenance

- [cauliflowermossgrape/idrive7-apps](https://github.com/cauliflowermossgrape/idrive7-apps): Redline, eDrive, Fault Scanner, M Vitals, Warm-Up, Service, Virtual Dyno, Live Data and Ambient Config adaptations.
- [bimmer-lab/apps](https://github.com/bimmer-lab/apps): Cluster Themes adaptation.
- [Hyperionism/idrive7-cockpit-plus](https://github.com/Hyperionism/idrive7-cockpit-plus): Cockpit+ adaptation.
- Each independent repository records its accepted upstream commit, original license, credits, instructions, screenshots and local changes. See the [upstream policy](UPSTREAM_POLICY.md).

Upstream checks run on a 12-hour policy cadence. Only compatible and qualified changes may be integrated. Preserve local branding, functionality, original identities and prior eligible versions. M_Tube is excluded from external automatic source integration. Documentation updates are English-only and must distinguish source versions, releases and actual central distribution.

## Package integrity and shared dependencies

M_STORE mirrors eligible published packages and icons into snapshot releases after checking metadata and asset hashes. Failed synchronization retains the previous eligible catalog. Offers without eligible packages are not installable. Duplicate IDs and unresolved shared-runtime conflicts block publication; the newest dependency is not automatically assumed compatible. The dependency qualification mechanism is subject to its own development and verification; the policy is not proof of completed qualification.

M_Cockpit Plus remains withdrawn, although explicitly retained helper components and Maps on cluster remain in the catalog. The selected shared `cluster-render` version is 2.9.11; catalog-level minimum-version exceptions do not prove physical runtime coexistence. Do not install competing versions of the renderer. M_HEALT and M_Scanner (formerly M_FaultScanner) are experimental; see [sync status](status.json) for their runtime contract. M_signals is blocked by `idrive7-renderd` review. Do not bypass these restrictions. Test with the vehicle stationary.

## Original app references

- [Warm-Up](https://github.com/cauliflowermossgrape/idrive7-apps/tree/24afb6465027f4b4cb342251ae7ae306c8643086/apps/warmup) — upstream 1.12.13; M 1.12.14.
- [Service](https://github.com/cauliflowermossgrape/idrive7-apps/tree/24afb6465027f4b4cb342251ae7ae306c8643086/apps/service) — upstream 1.7.9; M 1.7.11; read-only CBS.
- [Virtual Dyno](https://github.com/cauliflowermossgrape/idrive7-apps/tree/24afb6465027f4b4cb342251ae7ae306c8643086/apps/dyno) — upstream 1.7.0; candidate 1.7.1; estimates only, not a physical dynamometer.
- [Cluster Themes](https://github.com/bimmer-lab/apps/tree/bfecc14c23053159a461fe39f8977fa9686d66bf/apps/cluster_themes) — upstream 0.19.11; M 0.19.12.
- [Live Data](https://github.com/cauliflowermossgrape/idrive7-apps/tree/24afb6465027f4b4cb342251ae7ae306c8643086/apps/live_data) — upstream 1.2.20; candidate 1.2.21.
- [Ambient Config](https://github.com/cauliflowermossgrape/idrive7-apps/tree/24afb6465027f4b4cb342251ae7ae306c8643086/apps/ambient_config) — upstream 2.8.16; candidate 2.8.17.

[Releases](https://github.com/nunovelasco-creator/M_STORE/releases) · [Actions](https://github.com/nunovelasco-creator/M_STORE/actions) · [Issues](https://github.com/nunovelasco-creator/M_STORE/issues)
