from langgraph.graph import END, START, StateGraph

from nodes.approval import execute_approved, reject_change, request_approval, route_approval
from nodes.memory import load_preference
from nodes.specialists import report_a, report_b
from nodes.supervisor import summarize
from state_v3 import MissionContext, MissionState


def build_graph(checkpointer, store):
    # TODO(Q2): 가져온 노드와 엣지를 이어 그래프를 구성한다. 승인 분기와 체크포인터·Store도 연결한다.
    # 상태는 MissionState, 실행 중 꺼내 쓸 담당자·총괄 함수는 MissionContext로 받는다.
    graph = StateGraph(MissionState, context_schema=MissionContext)

    # 노드 등록: 이름과 실행할 함수를 짝짓는다.
    graph.add_node("load_preference", load_preference)
    graph.add_node("report_a", report_a)
    graph.add_node("report_b", report_b)
    graph.add_node("summarize", summarize)
    graph.add_node("request_approval", request_approval)
    graph.add_node("execute_approved", execute_approved)
    graph.add_node("reject_change", reject_change)

    # 선호 조회 → 담당자 A → 담당자 B → 총괄 → 승인 순서로 잇는다.
    graph.add_edge(START, "load_preference")
    graph.add_edge("load_preference", "report_a")
    graph.add_edge("report_a", "report_b")
    graph.add_edge("report_b", "summarize")
    graph.add_edge("summarize", "request_approval")

    # 승인 분기: route_approval이 돌려준 decision 값에 따라 다음 노드를 고른다.
    graph.add_conditional_edges("request_approval", route_approval, {
        "approve": "execute_approved",  # 승인하면 변경을 저장한다.
        "reject": "reject_change",  # 거절하면 저장하지 않고 끝낸다.
        "again": "request_approval",  # 수정한 선택은 다시 승인받는다.
    })

    # 저장했거나 거절했으면 그래프를 끝낸다.
    graph.add_edge("execute_approved", END)
    graph.add_edge("reject_change", END)
    # 체크포인터는 승인 대기 상태를, Store는 사용자별 선호를 보관한다.
    return graph.compile(checkpointer=checkpointer, store=store)
