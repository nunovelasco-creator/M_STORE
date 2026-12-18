# Dependency qualification and rollback

The dependency qualification workflow is read-only. Discovery, release metadata
and host regression tests are not proof that a native runtime works on an MGU.

## Target evidence contract

`dependency_evidence.expected_report` builds an exact test contract for one
candidate dependency, its complete consumer graph and the resolved environment
for every direct and transitive consumer. The trusted target harness must run
against the exact package bytes and report the observed environment for each
consumer, with successful integrity and target runtime tests.

The artifact must be named `dependency-target-evidence` and contain exactly one
file, `target-evidence.json`. Its JSON must include:

- `qualification`: the exact object returned by `expected_report`;
- `run_id` and `head_sha`: the GitHub Actions run and reviewed harness revision;
- `scope`: `target_runtime`, and `target`: `MGU-ID7`;
- `results`: a mapping keyed by every consumer, with
  `observed_environment` (the measured version, SHA-256, size and contract of
  every installed component) and `tests` (named results including
  `exact_artifact_integrity` and `target_runtime_regression`).

The verifier checks the approved workflow repository, ID, path, branch and
immutable commit, a successful manual run, the exact approved MGU runner job
and its required steps, the GitHub artifact association and archive digest,
and complete exact graph coverage. It rejects reruns, host-only evidence,
missing consumers, changed artifacts and stale graphs.

**No physical or equivalent target harness has been approved.**
`TRUSTED_TARGET_WORKFLOWS` is intentionally empty. Only add an entry after
reviewing a real harness and its controlled target infrastructure. Unit-test
fixtures are not qualifying evidence.

The staging script accepts one candidate record at a time, verifies its
configured provider, exact release entry, trusted evidence, and both the
candidate and previous package bytes. Direct release-only sources remain
discovery-only until a verified native manifest adapter exists. A changed
runtime or platform contract requires separate review. Staging never publishes
anything or modifies the production catalog.

## Isolated rollback

Successful staging emits `dependency-rollback.json` with the exact before and
after catalogs, their canonical SHA-256 digests and the affected dependency.
The rollback script verifies that the current catalog is identical to the
post-upgrade state, that only one tool was upgraded and that the previous
package bytes are still available and match their hash:

```sh
python scripts/dependency_rollback.py --current dependency-candidate.json \
  --snapshot dependency-rollback.json --output rollback-candidate.json
```

The output must be a new, separate file. Applying a rollback to production
requires a reviewed publication path, verification of the deployed catalog
and durable storage of the trusted snapshot. The Actions report is not yet a
durable production rollback registry. Do not apply a stale snapshot to a
changed catalog and do not publish from this qualification workflow.
