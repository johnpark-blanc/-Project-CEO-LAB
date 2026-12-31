# CEO LAB [V3] Multi-Agent

시장 담당과 재무 담당의 의견을 바탕으로 전체 조사와 잠재 고객 5명 인터뷰를 비교합니다.

## 실습 순서

| 단계 | 과제 | 관련 파일 |
| --- | --- | --- |
| Q1 | 담당자별 Agent 구성하기 | nodes/specialists.py |
| Q2 | 두 보고서를 비교해 대안 제시하기 | graph_v3.py, nodes/supervisor.py |
| Q3 | 승인 대기 상태 조회 및 재개 | run_v3.py |
| Q4 | 사용자별 선호 저장하기 | nodes/memory.py |
| Q5 | 승인·거절·수정 처리하기 | nodes/approval.py |
| Q6 | [V3] 테스트 및 제출 | EVALUATION.md |

## 설치와 실행

V2 저장소에서 `v3` 브랜치를 만들고 키트 안의 파일을 기존 프로젝트 폴더에 복사하세요. 이전 버전의 `README.md`와 `EVALUATION.md`는 이름을 바꿔 보관하세요.

가상환경을 활성화한 뒤 아래 명령으로 패키지를 설치하세요. 기존 `.env`를 그대로 사용하세요. 파일이 없다면 프로젝트 최상위 폴더에 `.env.example`을 복사해 `.env`를 만들고 `OPENAI_API_KEY=` 뒤에 발급받은 키를 입력하세요.

```powershell
python -m pip install -r requirements-v3.txt
```

두 담당자의 보고서를 비교한 뒤 다음 중 하나를 선택하세요.

- `pilot`　잠재 고객 5명 인터뷰 업무를 등록
- `survey`　가상 시장조사 비용 250만 원을 집행

TODO를 완성한 뒤 `python run_v3.py`를 실행하세요.

## 승인 절차

1. `start user1 t1`을 입력한 뒤 선호와 요청을 입력하세요.
2. `show user1 t1`으로 승인 대기 중인 제안을 확인하세요.
3. 승인하려면 `approve user1 t1`, 거절하려면 `reject user1 t1`을 입력하세요.
4. 다른 대안을 선택할 때는 `edit user1 t1 OPTION`의 `OPTION`을 화면에 표시된 ID로 바꾸세요. 수정 후에는 다시 승인해야 합니다.

`user1`은 사용자 ID, `t1`은 스레드 ID입니다. 프로그램을 종료하면 메모리에 보관한 승인 대기 상태와 사용자 선호는 사라집니다. 이미 저장한 데이터는 `data/state.json`에 남습니다.

## 구현 기준

**Q1**　`scenario_v3.json`에서 각 역할에 지정한 읽기 전용 도구만 연결하세요. 요청 문자열을 받아 보고서를 문자열로 반환하는 함수 두 개를 튜플로 묶어 반환하세요.

**Q2**　두 보고서와 상황, 사용자 선호, 선택지를 JSON 문자열로 변환해 Supervisor에 전달하세요. `summary`는 `proposal`에 저장하고, `option_id`가 허용 목록에 없으면 `recommended`를 사용하세요. 선호 조회 → 담당자 A → 담당자 B → Supervisor → 승인 순으로 노드를 연결하세요.

**Q3**　`build_checkpointer()`에서 `InMemorySaver`를 반환하세요. 프로그램을 시작할 때 그래프와 체크포인터를 한 번만 만들고 모든 명령에서 재사용하세요.

**Q4**　Store에서 네임스페이스는 `("v3_preferences", user_id)`, 키는 `profile`로 지정하세요. `preference`와 새 `operation_id`를 반환하고 `baseline`에는 `current_snapshot()`의 결과를 기록하세요. `decision`과 `result`는 비워 두세요.

**Q5**　`interrupt`로 제안과 대안을 보여 주세요. 수정하면 선택한 ID를 검사하고 `again`으로 돌아가 다시 승인을 받으세요. `reject`에서는 데이터를 유지하고 `approve`에서만 변경 직전의 상태를 검증한 뒤 저장하세요.

`EVALUATION.md`의 사례를 확인한 뒤 `v3` 브랜치에서 PR을 제출하세요.
