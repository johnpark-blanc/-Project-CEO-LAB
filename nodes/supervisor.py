import json

from langgraph.runtime import Runtime

from domain import SCENARIO, choose_option
from state_v3 import MissionContext, MissionState


def summarize(state: MissionState, runtime: Runtime[MissionContext]):
    # TODO(Q2): 두 보고서와 선호·옵션을 총괄에게 넘기고 허용된 옵션만 반환한다.
    # 총괄이 비교할 자료(요청·상황·선호·두 보고서·선택지)를 JSON 문자열 하나로 묶는다.
    payload = json.dumps({
        "요청" : state["request"],
        "상황" : SCENARIO["event"],
        "선호" : state.get("preference", ""),
        "보고서" : {"시장 담당" : state["expert_a"], "재무 담당" : state["expert_b"]},
        "선택지" : SCENARIO["options"],
    }, ensure_ascii=False)  # 한글을 \uXXXX로 바꾸지 않고 그대로 넘긴다.

    # 총괄 모델을 호출한다. 결과는 summary(설명)와 option_id(선택한 안)이다.
    report = runtime.context["supervisor"](payload)

    # 총괄이 고른 안의 ID를 꺼내 옵션 목록에 실제로 있는지 확인한다.
    option_id = report["option_id"]
    if choose_option(option_id) is None:  # 허용 목록에 없는 ID는 기본 추천안으로 바꾼다.
        option_id = SCENARIO["recommended"]
    # 설명은 proposal에, 확정한 선택은 option_id에 저장해 승인 노드로 넘긴다.
    return {"proposal": report["summary"], "option_id": option_id}
