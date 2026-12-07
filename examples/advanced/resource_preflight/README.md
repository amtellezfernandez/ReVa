# Can my laptop run the evaluation?

Start with a hardware and dependency check:

```bash
uv run reva readiness
```

To measure a small real physics workload, use the optional MuJoCo example:

```bash
uv run --extra mujoco python examples/advanced/resource_preflight/benchmark_mujoco.py
```

This moves through a minimal slider simulation with zero motor control. It
measures runtime and memory for that diagnostic; it does not measure robot
task success or a VLA model. The extra dependency is needed only for this example.

The visual SmolVLA script requires separate qualified model assets and a
compatible runtime. See [resource checks](../../../docs/resource-preflight.md)
and [visual model execution](../../../docs/visual-vla-transport.md).
