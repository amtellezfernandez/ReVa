# Evaluate saved trajectories without a simulator

Use this pattern to compare policy outputs on the same recorded inputs.
No checkpoint downloads, simulator or training are required for the fixture.

```bash
uv run examples/advanced/offline_eval/run.py
```

The example binds the input file by digest, checks that trajectory IDs do
not cross the training/evaluation split, and measures mean squared error
per held-out action component. The two tiny predictors should report
MSE 0.885 and 0.000. These values demonstrate the mechanism.

Each attempt gets the usual frozen identity, receipt and artifact manifest
under `runs/offline-evaluation/`. An offline loss has no binary task success,
and it does not predict success in closed-loop evaluation.

Replace the fixture predictor and dataset with your native model and pinned
data. Keep model-specific preprocessing, alignment and loss definitions in
the protocol. For features or latent states, use the appropriate reference
representation and metric rather than converting them to robot actions.
When inputs, checkpoint or protocol implementation change, use a new
output directory and update the frozen identities.
