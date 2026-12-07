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

Follow the [experiment tutorial](../examples/README.md) in order:

1. Run a small reaching task and compare two replanning settings.
2. Change the settings and inspect the saved results.
3. Freeze and run the same experiment as a paired study.
4. Compare two native models on matched initial conditions.
5. Design a study that varies models, settings and tasks.
6. Connect an existing benchmark and verify native outcomes with the [benchmark guide](benchmark-adapter.md).
7. Replace the model and simulator with your own using the [adapter guide](adapter-authoring.md).

## Advanced topics

- [Workflow and CLI reference](workflows.md)
- [Architecture](architecture.md)
- [Resource and hardware checks](resource-preflight.md)
- [Passing images to external models](visual-vla-transport.md)
- [Cluster execution](cluster-execution.md)
- [Research applications](research-applications.md)
- [Source attribution](source-attribution.md)
