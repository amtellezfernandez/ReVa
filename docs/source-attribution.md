# Source attribution

ReVa is a standalone evaluation library. It does not vendor a simulator,
robot policy, model checkpoint, dataset, or product runtime.

Some optional adapters were designed against public interfaces from external
projects (for example, Gymnasium, MuJoCo, URDF Studio, and AlpaBridge). Those
projects remain the authority for their own execution, scoring, assets, and
licenses. ReVa only records the boundary data needed to compare runs: task
identity, observations, actions, outcomes, timing, and artifact digests.

When an adapter is based on an external interface, cite that project and its
benchmark paper in your study. Do not describe a ReVa run as an official
benchmark result unless the benchmark's own evaluator, version, assets, and
aggregation were used and checked against the native path.

## Reproducibility boundary

The repository contains dependency-light adapters, deterministic fixtures, and
tests for ReVa's contracts. Optional model and simulator integrations are
explicitly marked and may require separate environments, checkpoints, assets,
or licenses. A passing ReVa smoke test therefore verifies the evaluation
plumbing; it does not certify a model, simulator, or real-robot result.

For a new integration, record the external project's name and revision in the
run manifest, compare a small set of identical native and adapted episodes,
and publish the exact adapter and benchmark versions with your results.
