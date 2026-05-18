from dataclasses import dataclass, field


@dataclass
class WorkflowState:
    experiment_spec: str
    requirements: dict | None = None
    hardware_config: dict | None = None
    arduino_code: str | None = None
    review_result: dict | None = None
    revision_count: int = 0
    final_code: str | None = None
    readme: str | None = None
