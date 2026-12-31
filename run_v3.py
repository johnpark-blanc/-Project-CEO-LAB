import logging
import os
from typing import TypedDict

from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().with_name(".env"), encoding="utf-8-sig")

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command

from agent_v2 import MODEL, SearchReview, ask_json
from domain import SCENARIO
from graph_v3 import build_graph
from nodes.specialists import build_specialists
from rag import build_search_tool


class SupervisorReport(TypedDict):
    summary: str
    option_id: str


def context():
    model = ChatOpenAI(model=MODEL, use_responses_api=True, reasoning_effort="low")
    reviewer = model.with_structured_output(SearchReview, method="json_schema")

    def search_review(question, query, evidence):
        return ask_json(reviewer, "질문의 근거가 있으면 relevant를 참으로 반환하세요. "
                        "부족하면 새로운 검색어 rewrite를 제시하세요.",
                        {"question": question, "query": query, "evidence": evidence})

    supervisor_model = model.with_structured_output(SupervisorReport, method="json_schema")

    def supervisor(payload):
        return supervisor_model.invoke([
            SystemMessage(content="두 보고서와 선호를 비교해 선택지별 장단점, 근거, 누락을 한국어로 설명하세요. "
                          "선택한 option_id와 설명을 반환하세요. 옵션에 없는 변경을 제안하거나 실행됐다고 말하지 마세요."),
            HumanMessage(content=payload),
        ])

    return {"experts": build_specialists(model, build_search_tool(search_review)),
            "supervisor": supervisor}


def build_checkpointer():
    # TODO(Q3): InMemorySaver 인스턴스를 만들어 반환한다.
    # 승인 대기 상태를 스레드 ID별로 프로그램 메모리에 보관한다. 프로그램을 종료하면 사라진다.
    # main()에서 한 번만 만들어 모든 명령이 같은 저장소를 쓰게 한다. 다시 만들면 대기 중인 요청을 잃는다.
    return InMemorySaver()


def pending(snapshot):
    return next((event.value for task in snapshot.tasks for event in task.interrupts), None)


def invoke(graph, payload, config, **kwargs):
    """한 명령이 실패해도 CLI와 메모리 체크포인트를 유지한다."""
    try:
        graph.invoke(payload, config, **kwargs)
    except Exception as error:  # noqa: BLE001 - 교육용 CLI: 오류를 보여 주고 계속 실행한다.
        logging.getLogger(__name__).exception("명령 실행 실패")
        print(f"실행 중 오류가 발생했습니다. 저장 상태를 확인하세요. ({type(error).__name__}: {error})")


def run(graph, runtime):
    print("명령: start USER THREAD | show USER THREAD | approve USER THREAD | "
          "reject USER THREAD | edit USER THREAD OPTION | quit")
    while (line := input("> ").strip()) != "quit":
        parts = line.split()
        if len(parts) not in (3, 4):
            print("명령과 USER THREAD를 입력하세요.")
            continue
        action, user, thread = parts[:3]
        if len(parts) != (4 if action == "edit" else 3):
            print("인자 수를 확인하세요.")
            continue
        config = {"configurable": {"thread_id": f"{len(user)}:{user}{thread}"}}
        snapshot = graph.get_state(config)
        waiting = pending(snapshot)
        if action == "start" and not snapshot.values:
            preferred = input("저장할 선호(없으면 Enter)> ").strip()
            request = input("미션 요청(기본 미션은 Enter)> ").strip() or SCENARIO["event"]
            invoke(graph, {"request": request, "user_id": user, "preferred": preferred},
                          config, context=runtime)
        elif action in ("approve", "reject", "edit") and waiting:
            response = {"decision": action}
            if action == "edit":
                response["option_id"] = parts[3]
            invoke(graph, Command(resume=response), config, context=runtime)
        elif action != "show":
            print("새 THREAD에서 시작하거나 대기 중인 THREAD에 응답하세요.")
            continue
        snapshot = graph.get_state(config)
        for key in ("preference", "expert_a", "expert_b"):
            if snapshot.values and snapshot.values.get(key):
                print(f"{key} · {snapshot.values[key]}")
        print(pending(snapshot) or (snapshot.values or {}).get("result") or "기록 없음")


def main():
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("프로젝트 폴더의 .env에 OPENAI_API_KEY를 입력하세요.")
    runtime = context()
    checkpointer = build_checkpointer()
    run(build_graph(checkpointer, InMemoryStore()), runtime)


if __name__ == "__main__":
    main()
