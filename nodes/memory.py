from uuid import uuid4

from langgraph.runtime import Runtime

from domain import current_snapshot
from state_v3 import MissionContext, MissionState


def load_preference(state: MissionState, runtime: Runtime[MissionContext]):
    # TODO(Q4): 사용자별 Store에 선호를 저장·조회하고 새 미션의 체크포인트 필드를 초기화한다.
    raise NotImplementedError('Q4 구현 필요')
