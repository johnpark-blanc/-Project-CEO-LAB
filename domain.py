import json
from pathlib import Path

from storage import load_data, save_data

SCENARIO = json.loads(Path(__file__).with_name("scenario_v3.json").read_text(encoding="utf-8"))


def current_snapshot():
    return load_data()


def choose_option(option_id):
    return next((option for option in SCENARIO["options"] if option["id"] == option_id), None)


def apply_approved(option, operation_id, baseline):
    """Recheck the snapshot and persist the change and receipt in one write."""
    data = load_data()
    receipts = data.get("v3_receipts", {})
    if operation_id in receipts:
        return receipts[operation_id]
    if data != baseline:
        return "업무 데이터가 변경됐습니다. 미션을 다시 시작해 주세요."

    action = option["action"]
    if action == "none":
        return "선택을 반영했습니다. 업무 데이터 변경은 없습니다."
    if action == "itinerary":
        record = {"trip_id": "TRIP-001", "day": 1, "attraction_id": "AT-003"}
        if record in data["itineraries"]:
            return "이미 등록된 일정입니다."
        data["itineraries"].append(record)
    elif action == "issue":
        records = data["issues"]
        record = {"project_id": "PROJ-001", "title": "잠긴 계정 로그인 차단 테스트",
                  "status": "TODO", "priority": "HIGH"}
        add_record(records, "ISSUE", record)
    elif action == "potion":
        record = next(item for item in data["characters"] if item["id"] == "CHAR-001")
        if record["potions"] <= 0 or record["hp"] >= record["max_hp"]:
            return "포션을 사용할 수 없습니다."
        record["hp"] = min(record["max_hp"], record["hp"] + data["potion_heal"])
        record["potions"] -= 1
    elif action == "task":
        records = data["tasks"]
        record = {"company_id": "COMP-001", "title": "잠재 고객 5명 인터뷰",
                  "status": "TODO", "priority": "HIGH"}
        add_record(records, "TASK", record)
    elif action == "spend":
        company = next(item for item in data["companies"] if item["id"] == "COMP-001")
        amount = option["amount"]
        if company["available_budget"] < amount:
            return "가용 예산이 부족합니다."
        company["available_budget"] -= amount
        record = {"company_id": company["id"], "amount": amount, "operation_id": operation_id}
        data.setdefault("transactions", []).append(record)
    else:
        raise ValueError("알 수 없는 승인 작업입니다.")

    result = f"반영 완료 · {json.dumps(record, ensure_ascii=False)}"
    data.setdefault("v3_receipts", {})[operation_id] = result
    save_data(data)
    return result


def add_record(records, prefix, record):
    ids = {item["id"] for item in records}
    number = 1
    while f"{prefix}-{number:03d}" in ids:
        number += 1
    records.append({"id": f"{prefix}-{number:03d}", **record})
