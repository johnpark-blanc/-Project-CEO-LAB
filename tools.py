from storage import load_data, save_data


def success(**data):
    return {"ok": True, "data": data}


def failure(code, message):
    return {"ok": False, "error": {"code": code, "message": message}}


def find(records, record_id):
    return next((record for record in records if record["id"] == record_id), None)


def valid_text(value):
    return isinstance(value, str) and bool(value.strip())


def valid_amount(value):
    return type(value) is int and value >= 0


def next_id(records, prefix):
    used = {record["id"] for record in records}
    number = 1
    while f"{prefix}-{number:03d}" in used:
        number += 1
    return f"{prefix}-{number:03d}"


def get_company_budget(company_id: str) -> dict:
    """회사 이름과 가용 예산을 조회한다."""
    #회사 ID로 검색해 회사명과 가용 예산을 조회한다.
    data = load_data()
    company = find(data["companies"], company_id)

    if company is None :
        return failure("NOT_FOUND", "회사를 찾을 수 없습니다.")

    return success(
        company_id=company["id"],
        name=company["name"],
        available_budget=company["available_budget"]
    )

def calculate_budget(company_id: str, estimated_cost: int) -> dict:
    """예상 비용을 반영한 잔액과 집행 가능 여부를 계산한다."""
    #예상 잔액과 집행 가능 여부를 계산하고 예산은 유지한다.
    if not valid_amount(estimated_cost):
        return failure("INVALID_INPUT", "예상 비용은 0 이상의 정수여야 합니다.")

    data = load_data()
    company = find(data["companies"], company_id)
    if company is None:
        return failure("NOT_FOUND", "회사를 찾을 수 없습니다.")

    available_budget = company["available_budget"]
    remaining_budget = available_budget - estimated_cost
    return success(
        available_budget=available_budget,
        estimated_cost=estimated_cost,
        remaining_budget=remaining_budget,
        can_execute=remaining_budget >= 0
    )


def create_task(company_id: str, title: str, priority: str) -> dict:
    """회사에 TODO 업무를 등록한다. 우선순위는 LOW, MEDIUM, HIGH다."""
    #회사·제목·우선순위를 확인한 뒤 TODO 업무를 추가한다.
    data = load_data()
    if find(data["companies"], company_id) is None:
        return failure("NOT_FOUND", "회사를 찾을 수 없습니다.")

    if not valid_text(title):
        return failure("INVALID_INPUT", "업무 제목을 입력해 주세요.")
    if priority not in ("LOW", "MEDIUM", "HIGH"):
        return failure("INVALID_INPUT", "우선순위는 LOW, MEDIUM, HIGH 중 하나여야 합니다.")

    task = {
        "id": next_id(data["tasks"], "TASK"),
        "company_id": company_id,
        "title": title,
        "priority": priority,
        "status": "TODO"
    }
    data["tasks"].append(task)
    save_data(data)
    return success(**task)


DOMAIN_TOOLS = (get_company_budget, calculate_budget, create_task)