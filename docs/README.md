# Getting started with ReVa

## What happens during an evaluation?

The simulator supplies an observation. The policy predicts an action sequence.
ReVa executes the chosen number of actions, requests a new observation and
calls the policy again. This repeats until the task ends or reaches its limit.

| Term | Meaning |
| --- | --- |
| Policy | Your model that predicts actions. |
| Simulator | Your environment that executes actions and determines success. |
| Action chunk | The sequence predicted in one model call. |
| Execution prefix (`action_prefix`) | How many predicted actions to execute before replanning. |
| Episode | One attempt at a task. |
| Campaign | A collection of episodes under specified settings. |
| Seed | An identifier used to control randomness where supported. |

## Follow these steps

1. [Run the first evaluation](../examples/README.md) with a mock model.
2. [Connect your model](adapter-authoring.md) and supply a compatible simulator.
3. Compare settings with the same task and initial conditions. Use the
   [campaign tools](workflows.md#campaign-compilation-and-execution) for larger studies.
4. Read the results in `summary.json` and retain the run files for verification.

## Advanced topics

- [Workflow and CLI reference](workflows.md)
- [Architecture](architecture.md)
- [Resource and hardware checks](resource-preflight.md)
- [Passing images to external models](visual-vla-transport.md)
- [Cluster execution](cluster-execution.md)
- [Research applications](research-applications.md)
- [Source attribution](source-attribution.md)
