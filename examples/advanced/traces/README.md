# Replay a saved policy trace

[The reference trace](mock-reference-policy.jsonl) is a tiny fixture containing
recorded predictions. It is used by [trace-policy.json](../campaigns/trace-policy.json)
to replay known outputs without loading a model.

See [trace parity](../../../docs/workflows.md#trace-parity) for the replay
command and digest checks. This is a test of the prediction/evaluation
interface, not evidence of a trained policy's quality.
