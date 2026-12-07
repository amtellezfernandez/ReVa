"""Campaign execution interfaces that do not require a robot simulator."""

from .evaluation import AttemptContext, EvaluationProtocol, ProtocolResult

from .inputs import InputArtifact
from .timing import measure_native_latency

__all__ = ["AttemptContext", "EvaluationProtocol", "InputArtifact", "ProtocolResult", "measure_native_latency"]
