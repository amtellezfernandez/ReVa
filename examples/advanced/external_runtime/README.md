# Connect a model running in another environment

If your model and simulator can run in the same Python environment, start
with the [simple adapter](../../../docs/adapter-authoring.md). You do not need
this process interface.

When runtimes require different dependencies, ReVa can send observations to a
separate Python process and receive its action chunks. The model stays loaded
in that process throughout the evaluation.

Run the [external-process campaign](../campaigns/README.md) to see the
interface working without any extra dependencies. The two small mock scripts
implement the process messages for resetting, predicting, stepping and closing.

To use your own model, replace the mock prediction with your native model call,
preserve its action representation, and set the command in your campaign to
the Python executable from your model environment.

The SmolVLA script illustrates checkpoint loading in a separate LeRobot
environment. It needs an existing checkpoint and compatible input transforms;
it is not a complete LIBERO evaluation. See [runtime details](../../../docs/workflows.md#cross-backend-and-external-runtimes)
and [image transport](../../../docs/visual-vla-transport.md).
