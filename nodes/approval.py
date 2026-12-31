from langgraph.types import interrupt

from domain import SCENARIO, apply_approved, choose_option
from state_v3 import MissionState


def request_approval(state: MissionState):
    # TODO(Q5): interrupt로 작업을 멈추고 승인·거절·수정 응답을 분기한다.
    raise NotImplementedError('Q5 구현 필요')


def route_approval(state: MissionState):
    return state["decision"]


def execute_approved(state: MissionState):
    # TODO(Q5): 확정된 옵션과 미션 ID·원본 상태로 승인 작업을 적용한다.
    raise NotImplementedError('Q5 구현 필요')


def reject_change(state: MissionState):
    return {"result": "거절했습니다. 업무 데이터는 변경하지 않았습니다."}
