"""Check declared chunk bounds and fixed-prefix execution before actuation."""


def validate_chunk_schedule(*, predicted_length: int, action_prefix: int,
                            max_chunk_length: int | None,
                            variable_horizon: bool) -> int:
    """Return planned prefix length; unknown bounds preserve legacy behavior.

    A fixed-horizon adapter with a declared maximum cannot silently execute
    fewer actions than the requested prefix. Environmental termination can
    still end execution early after this validation.
    """
    if predicted_length <= 0:
        raise ValueError("Policy returned an empty action chunk")
    if max_chunk_length is not None:
        if action_prefix > max_chunk_length:
            raise ValueError("Requested action_prefix exceeds declared max_chunk_length")
        if predicted_length > max_chunk_length:
            raise ValueError("Prediction exceeds declared max_chunk_length")
        if not variable_horizon and predicted_length < action_prefix:
            raise ValueError("Fixed-horizon prediction is shorter than requested action_prefix")
    return min(predicted_length, action_prefix)
