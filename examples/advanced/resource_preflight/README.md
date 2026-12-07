# Check whether your machine can run an experiment

Before running a large evaluation, inspect available memory and installed
simulation/model dependencies:

```bash
uv run reva --readiness
```

## Run a physics diagnostic

```bash
uv run --extra mujoco python examples/advanced/resource_preflight/benchmark_mujoco.py
```

This executes a small MuJoCo slider model for three episodes of 500 steps.
It prints 1,500 simulated steps, elapsed wall time, simulation throughput
and process peak RSS. Actual timing and memory depend on your machine.

## Change

Try `--episodes 1 --steps 100` for a quicker check. Set
`--estimated-host-mib` to the declared host memory needed by the worker.
For your own experiment, include model, simulator and buffer allocations
in the estimate. The preflight checks capacity; it does not reserve memory.

## Results

`runs/resource-slider/` contains run evidence and episode resource
measurements. The terminal report contains the diagnostic throughput and
process-lifetime peak RSS. Use a fresh `--output` to retain earlier results.

The zero-motor policy and slider diagnose physics runtime performance;
they do not measure manipulation success or VLA inference. The
[visual SmolVLA example](run_visual_smolvla.py) requires separate qualified
model assets and a compatible environment.

See [resource checks](../../../docs/resource-preflight.md) and
[visual model execution](../../../docs/visual-vla-transport.md).
