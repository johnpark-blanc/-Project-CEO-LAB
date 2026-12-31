from uuid import uuid4

from langgraph.runtime import Runtime

from domain import current_snapshot
from state_v3 import MissionContext, MissionState


def load_preference(state: MissionState, runtime: Runtime[MissionContext]):
    # TODO(Q4): 사용자별 Store에 선호를 저장·조회하고 새 미션의 체크포인트 필드를 초기화한다.
    # 사용자마다 다른 서랍을 쓴다. 두 번째 값이 사용자 ID라서 다른 사용자와 섞이지 않는다.
    namespace = ("v3_preferences", state["user_id"])
    # 이번에 입력한 선호가 있을 때만 저장한다. 빈 값으로 기존 선호를 덮어쓰지 않는다.
    if state.get("preferred") :
        runtime.store.put(namespace, "profile", {"text": state["preferred"]})

    # 저장된 선호를 꺼낸다. 처음 온 사용자는 None이 돌아오므로 빈 문자열로 둔다.
    saved = runtime.store.get(namespace, "profile")
    preference = saved.value["text"] if saved else ""

    # 새 미션에 필요한 체크포인트 필드를 초기화한다.
    return {
        "preference": preference,
        "operation_id": uuid4().hex,     # 같은 미션을 두 번 저장하지 않게 하는 고유 ID
        "baseline": current_snapshot(),  # 승인 시점에 원본 데이터가 바뀌었는지 비교할 기준
        "decision": "",                  # 아직 승인·거절 전이므로 비워 둔다.
        "result": "",                    # 저장 결과 문구도 아직 없으므로 비워 둔다.
    }
