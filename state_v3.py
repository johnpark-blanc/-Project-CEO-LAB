from typing import Callable, TypedDict


class MissionState(TypedDict, total=False):
    request: str
    user_id: str
    preference: str
    preferred: str
    operation_id: str
    baseline: dict
    expert_a: str
    expert_b: str
    proposal: str
    option_id: str
    decision: str
    result: str


class MissionContext(TypedDict):
    experts: tuple[Callable[[str], str], Callable[[str], str]]
    supervisor: Callable[[str], dict[str, str]]
