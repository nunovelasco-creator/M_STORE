# Renderer compatibility review

M_FaultScanner 2.15.11 and M_HEALT 2.28.9 require idrive7-renderd 2.1.18 and mgu-inputgate 1.1.0 at upstream f4390c44b0ef2a6fd48a4ea2f3a2002b9f58ab80. Existing catalog apps require renderd 2.1.19. Different minima alone do not prove ABI incompatibility.

## Required evidence before enabling catalog entries

- Inspect published manifests and verify artifact digests against release metadata.
- Compare renderer 2.1.18 and 2.1.19 protocol, ABI and inputgate compatibility; run original and local regression suites against 2.1.19.
- Verify installer resolves minima without downgrading an existing runtime; reject unreviewed version pairs and duplicate component IDs.
- Verify diagnostic exclusions remain display-only, reversible and do not suppress vehicle warnings or raw diagnostic reports.
- Validate coexistence and rollback on a parked ID7 vehicle. Preserve all local branding and functionality.
- Only then add a narrowly scoped compatibility rule with regression tests and publish via the existing qualified workflow. Do not modify M_Tube provider or merge unreviewed upstream changes.

Status: evidence incomplete; existing catalog guard remains active.
