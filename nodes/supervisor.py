import json

from langgraph.runtime import Runtime

from domain import SCENARIO
from state_v3 import MissionContext, MissionState


def summarize(state: MissionState, runtime: Runtime[MissionContext]):
    # TODO(Q2): 두 보고서와 선호·옵션을 총괄에게 넘기고 허용된 옵션만 반환한다.
    raise NotImplementedError('Q2 구현 필요')
