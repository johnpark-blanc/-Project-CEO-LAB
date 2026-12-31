from langgraph.graph import END, START, StateGraph

from nodes.approval import execute_approved, reject_change, request_approval, route_approval
from nodes.memory import load_preference
from nodes.specialists import report_a, report_b
from nodes.supervisor import summarize
from state_v3 import MissionContext, MissionState


def build_graph(checkpointer, store):
    # TODO(Q2): 가져온 노드와 엣지를 이어 그래프를 구성한다. 승인 분기와 체크포인터·Store도 연결한다.
    raise NotImplementedError('Q2 구현 필요')
