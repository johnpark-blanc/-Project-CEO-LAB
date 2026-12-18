# CEO LAB 평가

초기값. COMP-001 가상 교육 스타트업, 가용 예산 3,000,000원. 기존 업무 TASK-001 고객 인터뷰(MEDIUM, TODO) 한 건. 예상 비용은 읽기 전용 계산이다.

| 사례 | 퀘스트 | 도구와 입력 | 기대 결과 |
|---|---|---|---|
| C-N1 | Q1 | get_company_budget(COMP-001) | 가용 예산 3,000,000원 |
| C-N2 | Q2 | calculate_budget(COMP-001, 1500000) | 예상 잔액 1,500,000원, 집행 가능 |
| C-N3 | Q2 | calculate_budget(COMP-001, 3500000) | 예상 잔액 -500,000원, 집행 불가 |
| C-N4 | Q3 | create_task(COMP-001, 시장조사, HIGH) | 새 ID와 TODO, 업무 2건, 예산 유지 |
| C-N5 | Q3 | create_task(COMP-001, 출시 준비, MEDIUM) | 새 ID와 TODO, 업무 2건, 예산 유지 |
| C-E1 | Q2 | calculate_budget(COMP-001, -1000000) | INVALID_INPUT, 예산 3,000,000원 유지 |
| C-E2 | Q3 | create_task(COMP-999, 시장조사, HIGH) | NOT_FOUND, 업무 1건 유지 |
| C-E3 | Q3 | create_task(COMP-001, 시장조사, URGENT) | INVALID_INPUT, 업무 1건 유지 |

정상 20건과 오류 12건을 정의했다. 강사는 입출력 코드 제작 시 초기 레코드를 실제 파일로 변환하고 복원 절차를 제공한다. 이 문서는 기대 결과이며 실제 구현 실행 검증은 이후에 진행한다.

## 도구 동작 명세

| 도구와 입력 | 성공 출력 | 실패 조건과 상태 변경 |
|---|---|---|
| `get_company_budget(company_id)` | 회사 ID·이름·가용 예산 | 없는 회사는 `NOT_FOUND`. 읽기 전용 |
| `calculate_budget(company_id, estimated_cost)` | 가용 예산·예상 비용·예상 잔액·예산 내 집행 가능 여부 | 없는 회사는 `NOT_FOUND`, 음수나 정수가 아닌 금액은 `INVALID_INPUT`. 예산 초과는 계산 성공으로 두고 집행 가능 여부를 거짓으로 반환하는 안. 읽기 전용 |
| `create_task(company_id, title, priority)` | 새 업무 ID·회사 ID·제목·우선순위·초기 상태 `TODO` | 없는 회사는 `NOT_FOUND`, 빈 제목 또는 허용 목록 밖 우선순위는 `INVALID_INPUT`. 성공 시 업무 한 건 추가. 예산 값 유지 |

예시. 가용 예산 300만 원에 예상 비용 350만 원이면 예상 잔액은 -50만 원, 집행 가능은 거짓이고 실제 가용 예산은 300만 원이다.

## Q4 통합 확인

위 사례를 자연어 요청으로 다시 실행해 모델의 도구 선택, 도구 실행 후 모델 재호출, 최종 응답과 종료를 확인한다. 변경 사례는 초기 상태로 복원한 뒤 실행한다.
