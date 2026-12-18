# M_STORE — Central BMW MGU application catalog

<!-- M-DOCS:BEGIN -->
## Current status

> Automatically generated from source, releases and catalog. This does not imply physical MGU validation. The descriptive sections below preserve project history.

- **Latest change on main:** [afa94103](https://github.com/nunovelasco-creator/M_STORE/commit/afa94103f18409b764eb2b82e09c742b33eadc0d) — 2026-12-17
- **Code and history:** [Commits](https://github.com/nunovelasco-creator/M_STORE/commits/main) · [Releases](https://github.com/nunovelasco-creator/M_STORE/releases) · [Tests / Actions](https://github.com/nunovelasco-creator/M_STORE/actions)

### M_STORE catalog — published status

| Application / component | Version | Status |
|---|---|---|
| Cluster renderer | 2.9.11 | Dependency |
| Cockpit+ FullView Companion | 1.1.0 | Dependency |
| M&#95;Tube Player | 1.2.0 | Dependency |
| M&#95;Tube SABR Player 1.0 | 1.0.0 | Dependency |
| Maps on cluster | 2.9.8 | Dependency |
| M&#95;Cluster | 0.19.14 | Available in catalog |
| M&#95;edrive | 2.11.30 | Available in catalog |
| M&#95;Tube V2.0 Alpha 3 | 2.0.4 | Available in catalog |
| M&#95;Redline | 2.1.34 | Available in catalog |
| Maps on cluster | 0.7.1 | Available in catalog |
| M&#95;Service | 1.7.13 | Available in catalog |
| M&#95;WarmUp | 1.12.16 | Available in catalog |
| M&#95;OEM Probe | 0.3.0 | Dependency |
| M&#95;OEM Visibility Lab | 0.4.2 | Available in catalog |
| M&#95;HEALT | 2.28.22 | Experimental — physical validation pending |
| M&#95;Scanner | 2.15.19 | Experimental — physical validation pending |
| mgu-deploy | 0.8.47 | Dependency |
| mgu-python | 1.0.3 | Dependency |
| idrive7-renderd | 2.1.19 | Dependency |
| mgu-inputgate | 1.2.2 | Dependency |
| M&#95;Dyno | 1.7.5 | Available in catalog |
| M&#95;LED | 2.8.19 | Available in catalog |
| M&#95;signals | 1.2.23 | Available in catalog |
| M&#95;Transmition | 1.5.24 | Available in catalog |
| M&#95;Engine | 0.9.30 | Available in catalog |
| M&#95;System | 1.0.12 | Available in catalog |
| M&#95;Vision AI | — | Preparing release package |
| M&#95;Cockpit Plus | — | Withdrawn — V2.0 validation pending |

[JSON catalog](catalog.json) · [Sync status](status.json) · [Upstream policy](UPSTREAM_POLICY.md) · [Installation channel](https://github.com/nunovelasco-creator/M_STORE/releases/tag/catalog)

### Recent changes

- [afa94103](https://github.com/nunovelasco-creator/M_STORE/commit/afa94103f18409b764eb2b82e09c742b33eadc0d) · 2026-12-17 — Sync verified public application catalogs
- [1d49ce17](https://github.com/nunovelasco-creator/M_STORE/commit/1d49ce179676ed558c296f31f235192e2ef31301) · 2026-12-17 — Pin verified M&#95;Tube Alpha 3 and M&#95;Redline HD packages for central distribution
- [c620fbb8](https://github.com/nunovelasco-creator/M_STORE/commit/c620fbb8f5a484e5584805306d1e5f80928a75a5) · 2026-12-17 — Admit six exact source-qualified HD launcher upgrades without changing runtime pins
- [9017cc83](https://github.com/nunovelasco-creator/M_STORE/commit/9017cc83c5d3762e2d04c9b8ed4413da6aab136a) · 2026-12-17 — Build immutable HD upgrades of exact installed Alpha 3 and Redline packages
- [60f4af99](https://github.com/nunovelasco-creator/M_STORE/commit/60f4af99f315047166473d94db55b6372acea219) · 2026-12-17 — Integrate approved HD branding and record main application integration
- [143d0e95](https://github.com/nunovelasco-creator/M_STORE/commit/143d0e9588169427252f1cb7575549f75e980932) · 2026-12-17 — Sync verified public application catalogs
- [25b38715](https://github.com/nunovelasco-creator/M_STORE/commit/25b387158062584c1ead1d531a724db79e115a15) · 2026-12-17 — Permit only exact owner-approved Redline 2.1.33 prerelease with pinned asset digests
- [ff97da44](https://github.com/nunovelasco-creator/M_STORE/commit/ff97da440c64aa29a7990496978894dfa9351b8c) · 2026-12-17 — Distribute owner-approved M&#95;Redline 2.1.33 lossless HUD experiment via verified catalog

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
| [M_Tube](https://github.com/nunovelasco-creator/M_Tube) | Independent multimedia application | Alpha 3 standard only |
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

**M_Tube V2.0 Alpha 3 (2.0.3)** standard is the only edition approved by the owner for M_STORE distribution since 2026-12-17. Installation ID: `m_tube_v2` (ID7). M_Tube Player 1.2.0 and M_Tube SABR Player 1.0 remain pinned. V1.7.3, V1.7.3 G, V1.6.11 PCM and V2.0G Alpha 3 are withdrawn from the catalog; source and release history are preserved. The approved versions and SHA-256 hashes are pinned in [sources.json](sources.json). Do not reintroduce withdrawn variants or replace the baseline without explicit owner approval. This is the owner's reference version, not a general physical compatibility certification.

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
