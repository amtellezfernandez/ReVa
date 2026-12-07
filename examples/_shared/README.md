# Shared tutorial code

These are the small model and environment implementations used by tutorials
01–04. You do not run them directly.

| File | What to replace in your own project |
| --- | --- |
| [reaching.py](reaching.py) | The simulator's reset, observation, action execution, termination and success methods, plus a simple policy. |
| [native_models.py](native_models.py) | Native model factories, observation conversion and action validation. |

Start with [tutorial 03](../03_compare_policies.py) to see the model adapter
in a complete evaluation, then [tutorial 04](../04_design_a_study.py) to reuse
the same models across a study. See the [adapter guide](../../docs/adapter-authoring.md)
for the native interface.
