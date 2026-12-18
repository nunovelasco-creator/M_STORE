# Shared tools candidate — 2026-12-18

- idrive7-renderd 2.1.19 → 2.1.20 and mgu-inputgate 1.2.2 → 1.3.0.
- Immutable upstream source: `4974da7d4bfe033e7b87cbb506b847e9e66c02f7`.
- Exact upstream tool trees are packaged with the currently published deploy tool source (0.8.47). Host regression and source-fingerprint gates precede staging. All affected consumer archives are verified by SHA-256 and size; only the two tool catalog entries can change.
- M_Tube 2.0.5 and dedicated Player/SABR assets remain unchanged. The new shared runtime still needs compatibility validation on the owner's stationary vehicle; the upstream steering-wheel gate has not yet been tested on a vehicle.
- This branch creates an isolated candidate artifact, not a production catalog or a release. Do not merge/publish it until qualification and parked physical checks are complete. Preserve the existing eligible versions for recovery.
