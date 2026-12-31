from langgraph.types import interrupt

from domain import SCENARIO, apply_approved, choose_option
from state_v3 import MissionState


def request_approval(state: MissionState):
    # TODO(Q5): interrupt로 작업을 멈추고 승인·거절·수정 응답을 분기한다.
    # 총괄이 고른 안(option_id)을 옵션 목록에서 찾는다.
    option = choose_option(state["option_id"])
    # 고를 수 있는 안을 "ID : 설명" 한 줄씩으로 만든다. edit 명령에 쓸 ID를 보여 주기 위해서다.
    choices = "\n".join(f" - {item['id']} : {item['label']}" for item in SCENARIO["options"])
    # 승인 화면에 그대로 출력될 문자열: 총괄의 제안, 선택한 안, 대안 목록
    message = (
        f"[승인 대기] {state['proposal']}\n"
        f"선택한 안: {option['id']} · {option['label']}\n"
        f"선택 가능한 ID:\n{choices}"
    )

    # 여기서 그래프가 멈추고 상태가 체크포인터에 저장된다.
    # approve·reject·edit 명령으로 재개하면 그 응답이 response로 돌아온다.
    response = interrupt(message)

    # 수정 요청이면 저장하지 않고 선택만 바꾼 뒤, again으로 이 노드에 돌아와 다시 승인받는다.
    if response["decision"] == "edit":
        chosen = choose_option(response.get("option_id"))  # 입력한 ID가 옵션 목록에 있는지 검사한다.
        if chosen is None:
            # 없는 ID면 왜 선택이 그대로인지 화면에 알려 준다. 재개할 때 한 번만 실행된다.
            print(f"'{response.get('option_id')}'은(는) 선택할 수 없는 ID입니다. 기존 선택을 유지합니다.")
        return {"decision": "again",
                "option_id": chosen["id"] if chosen else state["option_id"]}  # 없는 ID면 기존 선택을 유지한다.
    # approve 또는 reject는 그대로 넘겨 route_approval이 다음 노드를 고르게 한다.
    return {"decision": response["decision"]}


def route_approval(state: MissionState):
    # 조건부 엣지가 부르는 분기 함수다. approve·reject·again 중 하나를 돌려주면
    # graph_v3.py의 add_conditional_edges가 그 이름에 연결된 노드로 보낸다.
    return state["decision"]


def execute_approved(state: MissionState):
    # TODO(Q5): 확정된 옵션과 미션 ID·원본 상태로 승인 작업을 적용한다.
    # 승인된 안의 ID로 옵션 전체(action, amount 등)를 찾는다. edit으로 바꿨다면 바뀐 ID가 들어 있다.
    option = choose_option(state["option_id"])
    # 저장 직전에 검증하고 반영한다. operation_id로 중복 저장을 막고,
    # baseline과 현재 데이터가 다르면 저장하지 않고 안내 문구를 돌려준다.
    result = apply_approved(option, state["operation_id"], state["baseline"])
    # 결과 문구를 result에 넣으면 run_v3.py가 화면에 출력한다.
    return {"result": result}


def reject_change(state: MissionState):
    # 거절하면 apply_approved를 부르지 않는다. 결과 문구만 남기고 데이터는 그대로 둔다.
    return {"result": "거절했습니다. 업무 데이터는 변경하지 않았습니다."}
