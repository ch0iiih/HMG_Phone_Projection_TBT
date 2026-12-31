# Changelog

## 1.0.19 · 2026-12-31

- 교통섬을 왼쪽에 두고 우회전하는 경우, 순정 지도에서 먼저 갈라지는 전용도로가 우회전 출구에 연결된 것으로 확인되면 첫 분기 방향을 표시합니다.
- 고속도로 진입 램프는 진출로와 구분합니다. 진행 방향과 일치하는 두 갈래 분기가 확인될 때 확대하며, 도식이 바뀌면 다시 확인한 뒤 표시합니다.
- 회전교차로는 원형 도로에 연결된 지점과 분리된 도로가 다시 만나는 지점을 기준으로 가지 방향을 계산합니다.
- 1.0.13~1.0.18 시험판에서 개선한 로그 복사와 차선 진단, 고가차도 진입 구분, 요금소 중복 출력 억제, 다음 안내로 전환될 때 이전 거리 사용 방지도 포함했습니다.

확대 안내는 선택형 시험 기능입니다. 도로 연결 정보가 부족하면 일반 화살표나 출구 방향만 표시될 수 있습니다. 호스트 테스트와 일부 주행 기록 재생을 마쳤으며 1.0.19의 실차 화면은 아직 확인하지 못했습니다.

## 1.0.12 · 2026-12-13

- **여러 차선 메시지 누락 수정:** 차선 표시용 버퍼에 원본 진단 데이터(RAW1/생략 표시)를 덧붙여 뒤 차선 그룹의 공간이 부족해지던 경로를 제거했습니다. 표준 표시 데이터만 전달하고 원본 TLV는 별도 네이티브 로그로 기록합니다.
- 이전 ARM 변환기는 표시 데이터가 들어가는 최소 크기에서 한 차선은 통과하지만 2~8개 차선 메시지를 거부하는 경우가 재현됐습니다. 수정본은 1~8개 차선·버퍼 여유·진단 로그 유무·미지원 TLV 조합 288개에서 전체 메시지와 최종 검증을 통과했습니다.
- 회색·흰색·파란색 상태와 복합 방향은 수신값대로 유지합니다. 원본이 추천 상태를 구분하지 않는 경우 색상을 임의로 추정하지 않습니다.
- `lane-wire.log`에 버퍼와 분리한 원본 진단 기록을 추출합니다. 최종 차선 전송의 `lane_transport` 기록도 추가해 휴대폰 출력과 순정 출력의 순서를 비교할 수 있습니다.
- 자동 생성한 네이티브 함수 위치·코드 해시와 설치 recipe의 일치를 검증합니다. 공개 빌드·최초 설치 패키지 생성 절차도 정리했습니다.
- Java 44개·Python 13개 검사, ARM 변환 1,280조합·다차선 전체 메시지 288조합, 순정 Parcel 값 보존, 서명·ZIP·레이아웃 검사를 통과했습니다. **1.0.12의 실제 차량 재확인은 남아 있습니다.**

## 1.0.11 · 2026-12-13 · 로컬 시험 빌드

- **차선 수신 초기화 수정:** 네이티브 변환 함수 위치가 바뀌었는데 Java 검증이 이전 위치를 요구해 수신 활성화가 보류되던 불일치를 수정했습니다.
- 함수 위치·코드 길이·해시를 ELF 빌드 결과에서 생성하는 `LaneGuardLayout`을 추가했습니다. recipe와 Java 값이 다르면 검사에서 발견하도록 했습니다.
- 진단 로그 함수의 준비 여부가 차선 수신 전체를 막지 않도록 분리했습니다. 실행 가능한 분할 매핑에서도 진단 함수 주소를 확인합니다. 원본 해시·검증된 guard·콜백·인접 레코드 검사는 유지합니다.
- 부팅 ID·실행 버전·초기화 단계를 `lane-patch-status.txt`로 내보냅니다.
- 적용 후 로그에서 `ready`와 단일 차선 수신을 확인했지만 여러 차선 누락이 남았습니다. 표시 버퍼의 진단 데이터 문제는 1.0.12에서 추가 수정했습니다.

## 1.0.10 · 2026-12-10 · 로컬 시험 빌드

- **현재/다음 안내 전환 시 거리 혼입 수정:** 안내 목록이 먼저 바뀌고 거리가 나중에 도착할 때 이전 안내의 `0m` 또는 짧은 거리를 새 안내에 재사용하지 않습니다.
- 새 안내에 속한 명시적 거리로 시작하거나 새 거리 갱신을 기다립니다. 숫자 거리만 갱신될 때도 이전 표시용 문자열이 새 수치를 가리지 않도록 했습니다.
- 휴게소 직후 먼 요금소가 다음 안내일 때, 이전 휴게소의 짧은 거리 때문에 요금소 확대가 잠깐 켜졌다 꺼지는 경로를 보완했습니다.
- 같은 안내의 정상적인 `0m` 접근, 같은 인덱스의 도로명·차선 갱신, 패킷 내 필드 순서와 컴포넌트 분리는 유지합니다. 실제 출력 경로의 전환 재현 검사를 추가했습니다.

## 1.0.9 · 2026-12-10 · 로컬 진단 빌드

- 1.0.8~1.0.9 개발 구간에서 차선 원본 TLV를 불투명한 RAW1 메타데이터로 수집하는 경로와 Java 디코더·진단을 정리했습니다. 미지원 16비트 필드 ID·순서·중복·원본 바이트를 임의 해석하지 않고 보존하도록 했습니다.
- 수신 상태 `0/1/2`와 각도·강조 방향의 바이트 보존, 순정 Parcel 전달 및 원본 길이 제한을 검사했습니다. 일반 수신 필드의 색상 매핑은 바꾸지 않았습니다.
- 이 진단 구성에는 함수 위치 검증 불일치 및 여러 차선의 버퍼 공간을 소비하는 회귀가 있었습니다. 각각 1.0.11과 1.0.12에서 수정했습니다. 원본을 표시 패킷에 덧붙이는 방식은 현재 사용하지 않습니다.

## 1.0.8 · 2026-12-10 · 로컬 시험 빌드

- **일반 회전교차로 심볼 분기 보완:** 명시적으로 회전교차로인 안내가 좌우측 유지·도로 끝 좌우회전·일부 분기 유형으로 들어와도 각도별 심볼 선택으로 연결합니다.
- 한국 우측통행 기준 지원 회전 유형 44가지와 `-180°~180°`의 모든 정수 각도, 각도 미제공·일반 회전·도착/종료 보호를 포함한 15,935개 검사를 추가했습니다.
- 출구 각도가 없을 때는 임의의 직진 출구를 만들지 않고 방향 없음 상태와 문구·거리를 유지합니다. 모든 차종의 실제 심볼 렌더링 검증이나 확대 도식의 모든 가지 지원을 뜻하지 않습니다.
- 이 개발 구간의 차선 원본 진단 변경은 위 1.0.9 항목과 후속 수정 내역에 함께 기록했습니다.

## 1.0.7 · 2026-12-09 · 로컬 시험 빌드

- **지도 속성 기반 진출로 분류 추가:** 휴대폰이 일반 좌우회전으로 보내더라도, 매칭된 미래 교차점에서 자동차전용도로 본선이 이어지고 안내 방향이 연결로인 경우 순정 좌·우 진출로 도식을 선택합니다.
- 프로젝트 JNI 보조 라이브러리에 자동차전용도로·연결로 속성 읽기를 추가했습니다. 현재 노드/미래 지점 형식 7/8과 17워드 행을 추가하고 기존 13/15워드 형식 및 복합 교차로 처리를 유지했습니다.
- 안내 지점·거리·방향·본선 연속성을 확인하며 속성이 없거나 모호하면 기존 안내를 유지합니다. 도로 모양만으로 진출로를 추정하지 않습니다.
- 단일 교차점에 대한 보수적인 분류입니다. 복잡한 분기점 전체와 모든 차량 지도 데이터의 실차 검증은 남아 있습니다.

## 1.0.6 · 2026-11-30 · 로컬 시험 빌드

- **주행 중 짧은 TBT 소실 보완:** 활성 CarPlay 안내 사이에 순정 내비의 안내 지우기(type 8)가 끼어들던 경로를 최종 Binder 전송 지점에서도 차단합니다.
- 기존 최근 안내 보호 시간(2.5초) 안에서 순정 지우기만 제한합니다. CarPlay의 실제 안내 종료·도착, 순정의 비어 있지 않은 안내와 유효기간 만료 처리는 유지합니다.
- 차단된 호출을 완료된 전송으로 기록하지 않고 `stock_clear_suppressed`로 구분합니다. 보호값 쓰기 실패 진단도 보완했습니다.
- 기록된 전송 간격을 이용한 302건 재현과 종료·만료·잘못된 보호값·권한 오류 검사를 추가했습니다. 재현은 보호값이 정상 공유되는 조건의 호스트 검사이며 실차 결과와 구분합니다.

---

# Phone Projection TBT 1.0.5

1.0.0 이후의 공통 수정 사항을 모은 일반 릴리즈입니다. 교차로 확대 안내는 계속 선택 가능한 시험 기능입니다.

## 변경 사항

- **AA 카메라·임시 안내 혼입 보완:** 경로와 맞지 않는 짧은 거리가 방향 없는 안내에 섞여도 기존 회전 아이콘·거리를 유지하도록 보완했습니다.
- **교차로 진입점 보완:** 완전히 관측된 작은 교차로에서 내부 연결이 진입 도로로 선택된 경우, 실제 외부 진입 도로와 거리를 다시 맞춥니다.
- **빈 회전교차로 확대 방지:** 도로 가지를 확보하지 못하면 빈 원형 대신 일반 회전교차로 안내를 유지합니다.
- **요금소 상태 재전송:** 이름·거리 막대가 같아도 요금소 상태를 다시 적용하도록 보완했습니다.
- **도착 시간 선택:** 12시간·24시간·차량 시간 설정 중 선택할 수 있습니다.
- **CN7 PE 시험 기능 삭제:** 1.0.4의 계기판 시작 신호 보완 시험 옵션과 관련 코드를 제거했습니다.

## 설치

- **기존 설치 업데이트:** `phone-projection-tbt-1.0.5.zip`을 풀지 않고 USB `HMGAPI/updates/`에 넣고 적용·재시작해 주세요.
- **처음 설치:** `phone-projection-tbt-1.0.5-usb-install.zip`을 풀고, 나온 `NEMESIS.data`와 안쪽 `phone-projection-tbt-1.0.5-nemesis-package.zip`을 USB 최상위에 함께 넣어 주세요. 안쪽 ZIP은 풀지 마세요.
- **NEMESIS 애플리케이션 패키지:** `phone-projection-tbt-1.0.5-nemesis-package.zip`입니다. USB 설치 묶음과 용도가 다릅니다.
- HMG-API 1.0.2 이상, 차량에 맞는 맵과 `Hooks on (map checked)`가 필요합니다.

시간 형식은 TBT 설정 → **도착 예정 시간 표시**에서 선택한 뒤 적용·재시작해 주세요. 앞자리 `0` 및 거리의 `.0` 표시 방식 선택은 지원하지 않습니다.

## 검증

39개 Java·10개 Python 시험, 카메라/방향 없는 안내의 실제 입력 재생, 기존 교차로 입력 재생, D8 변환·서명·ZIP 무결성 검증을 통과했습니다. 호스트 시험과 로그 재생은 실차 화면 검증을 대신하지 않습니다. 순정 엔진·차량 원본 로그·서명 개인키는 배포하지 않습니다.

[호환성](https://github.com/ch0iiih/HMG_Phone_Projection_TBT/blob/main/COMPATIBILITY.md) · [설치](https://github.com/ch0iiih/HMG_Phone_Projection_TBT/wiki/Installation) · [변경 이력](https://github.com/ch0iiih/HMG_Phone_Projection_TBT/blob/main/CHANGELOG.md)

## English

General release combining the fixes since 1.0.0: isolate conflicting distances in directionless AA notices, correct verified short internal junction approaches, avoid empty rotary enlargement, reapply toll state, select 12/24-hour arrival format, and remove the 1.0.4 CN7 PE start-handshake experiment. Enlargement remains optional and experimental. All 39 Java and 10 Python suites and real-input replays passed; in-vehicle validation remains separate.

---
## 1.0.4 — CN7 PE 비교 시험본

순정 CarPlay 시작/종료 상태 신호를 선택적으로 보내는 시험 옵션과 상태 진단을 추가했습니다. 원인 및 실차 개선은 확인되지 않았으며 사용자 요청으로 1.0.5에서 해당 기능을 삭제했습니다.

---
# Phone Projection TBT 1.0.3 — 테스트 수정본

GitHub 이슈 #3의 DN8 HEV / Android Auto + 네이버 지도 1.0.2 제보를 검토한 수정본입니다. 실차 재시험 전이며 GitHub 일반 릴리즈 게시본은 아닙니다.

- 회전교차로의 도로 가지가 없을 때 타입 32·가지 마스크 0인 빈 원형 확대를 보내던 경로를 중단했습니다. 완전한 도로 형상을 확보하지 못하면 일반 회전교차로 아이콘을 유지합니다. 실제 도로 가지를 새로 만들지 않습니다.
- 요금소의 같은 막대 값·같은 이름을 재전송할 때 수신부가 재알림을 생략하던 경로를 보완했습니다. 요금소 상태 재알림을 200ms 간격으로 허용하고, 수신부의 200ms 합치기 제한 안에서 실제 순정 API 상태 두 종류를 다시 적용합니다. 다른 순정 필드·객체, 연결 해제·기한 만료 시 원상 복구는 유지합니다. 현장 화면의 두 도형 교대가 해소되는지는 재검증이 필요합니다.
- TBT 설정에 도착 예정 시간 12시간 / 24시간 / 차량 시간 설정 선택을 추가했습니다. AA와 CarPlay 모두 순정 API의 시간 형식 1/2를 사용하며, 시각 값은 0~23시를 유지합니다. 기본값은 기존과 같은 24시간입니다. 적용·재시작해 주세요.

남은 제한: `H:MM/HH:MM` 앞자리 0과 `90.0km`의 소수점 노출은 확인된 API에서 별도로 선택할 수 없습니다. km가 10 이상이면 정수 수치를 보내는 기존 처리는 유지합니다. 휴대폰과 문구 교대 위상 차이는 수집 로그만으로 화면 간 지연을 확정할 수 없습니다. 고가·지하차도 정보가 없는 직진/10시/2시 안내를 구조물로 추정해 바꾸지 않습니다.

검증: 39개 Java 및 10개 Python 시험, 1.0.0 교차로 입력 재생(유효 도형 20 / 유지 포함 출력 34), 카메라 거리 혼입 실제 입력 재생, D8 변환·서명·ZIP 검증. 새 요금소 시험은 값·이름이 모두 같아도 두 실제 API 슬롯과 요금소명이 다시 전송되는지 확인합니다. 시험 통과는 실차 화면 검증을 대신하지 않습니다.

기존 설치: `phone-projection-tbt-1.0.3.zip`을 풀지 않고 USB의 `HMGAPI/updates/`에 넣고 적용·재시작해 주세요. 확대 안내는 계속 시험 기능입니다.

---
# Phone Projection TBT 1.0.2

교차로 내부의 짧은 연결 도로가 진입 도로로 선택되면, 내부 연결을 모순된 가지로 거부하고 안내 거리에도 내부 연결 길이를 중복 포함하는 경로를 보완했습니다. 실제 관측된 외부 진입 도로가 차량 방향과 유일하게 일치하고, 네 노드 이하의 완전한 연결·하나의 내부 연결·총 길이 200m 이하 등 제한을 충족할 때만 진입점을 바로잡습니다. 모호한 진입, 추가 내부 연결, 층위 속성, 거리 불일치, 미완성 형상은 계속 거부합니다. 교통섬 존재를 추정하거나 도로 가지를 새로 만들지 않습니다.

DN8 HEV 1.0.0 기록의 해당 좌회전 입력 35건은 0.1.92와 1.0.0 렌더러 모두 도형 검증 통과 0건이었습니다. 이전 주행에서는 일부 단일 노드 자료가 통과한 뒤 화면이 유지됐습니다. 수정 후 같은 35건에서 유효 형상 20건, 확인·유지 상태를 적용한 확대 출력 34건을 재현했습니다. 이는 로그 재생이며 실차 화면 검증은 아닙니다.

39개 Java 및 10개 Python 회귀 시험, 두 실제 입력 재생, D8·서명·ZIP 검증을 수행했습니다. 1.0.1의 AA 카메라 거리 혼입 수정도 포함합니다.

기존 설치는 업데이트 ZIP을 풀지 않고 HMGAPI/updates/에 넣어 적용·재시작해 주세요.

---
# Phone Projection TBT 1.0.1

Android Auto에서 카메라 알림 뒤 늦게 들어온 거리가 회전 거리를 덮는 경로를 보완했습니다. 카메라가 실제로 관측된 짧은 구간에서 급격히 줄어드는 거리를 걸러 내며, 거리 패킷이 알림보다 먼저 도착하는 경우를 위해 비정상적인 감소를 최대 1.5초 대기시킵니다. 실제 새 회전, 재탐색, 안내 종료에서는 보호 상태를 초기화합니다.

K5 DL3 0.1.97 로그의 직진 763m → 198m → 671m 구간을 재생해 198m 덮어쓰기를 차단하고 정상 거리 복귀를 확인했습니다. 초기 카메라 거리 452m가 의미 정보보다 먼저 들어오는 구간도 검사했습니다. 정확한 대상 식별 정보가 없는 거리 패킷에 대한 제한된 방어이며 모든 앱·상황의 무오류를 보장하지 않습니다.

38개 Java 시험과 10개 Python 시험, 실제 입력 재생, D8, 서명 및 ZIP 검사를 통과했습니다. 수정 후 실차 확인은 필요합니다.

기존 설치는 업데이트 ZIP을 풀지 않고 HMGAPI/updates/에 넣어 적용·재시작해 주세요. 최초 설치는 usb-install 묶음을 사용해 주세요.

---
# Changelog / 변경 내역

## 1.0.0 — 2026-11-17

일반 릴리즈입니다. 0.1.97의 수정 사항을 포함하고 표시 버전을 1.0.0으로 통일했습니다.

- CarPlay 구독 중단 복구와 확대 안내 로더 오류 방어를 추가했습니다.
- 도로명·안내 번호 변경에 따른 확대 전환과 문구 갱신 지연을 줄였습니다.
- AA 진출입로 분류를 보완하고 좌측 갈림길을 10시 방향으로 복원했습니다.
- 요금소명 재전송·확대 유지, 진출로 경로 각도, 회전교차로 연결 정보 처리를 수정했습니다.
- 24시간 ETA 형식을 요청하고 10km 이상 거리를 정수값으로 전달합니다. 소수점 표시 형식은 차량 UI에 따라 다릅니다.
- LX2 PE 및 수집된 DN8 HEV·K5 DL3·CK PE 엔진의 두 검증 해시를 허용합니다. 미등록 엔진의 지도 조회는 생략합니다.



> 0.1.59~0.1.97은 개발·시험 빌드의 이력입니다. 모든 번호가 GitHub 공개 릴리즈였던 것은 아니며, 적용 보류 항목과 후속 변경을 함께 기록했습니다. 각 버전의 구현·시험 결과는 해당 기능의 전체 차량 검증 완료를 뜻하지 않습니다.

## 0.1.97

- AA 좌측 갈림길을 10시 방향(71/330도), 우측 갈림길을 66/30도로 복원했습니다. 한국형 진출입로 선택자는 유지했습니다.
- ETA를 24시간 형식으로 요청하고 10km 이상 거리를 정수값으로 전달합니다. `.0` 표시 여부는 계기판 UI에 따릅니다.
- 고속도로 진출 확대를 순정 고정 도식의 우측17/90도·좌측18/270도로 수정했습니다.
- 회전교차로의 실제 원형 연결과 진입·출구까지의 경로 거리를 검증하도록 보완했습니다. 불완전한 가지는 만들지 않습니다.
- 요금소 확대의 거리 흔들림 허용, 1초 상태 재전송, 표시 상태 적용 이후 이름 재전송을 추가했습니다.
- AA 안내 종류·방향 변경 때 이전 안내 거리를 새 확대 화면에 사용하지 않도록 했습니다. 최신 화면 동작은 실차 재검증 대상입니다.

## 0.1.96

- Korea Projection의 한국용 소스와 비교해 AA 진입160~162, 진출163~165 선택을 반영했습니다. 이 버전의 갈림길173/174 선택은 0.1.97에서 복원했습니다.
- 같은 회전에서 지명만 바뀌면 3.5초 대기를 거치지 않고 즉시 갱신하도록 했습니다.
- 요금소명↔금액, 휴게소명↔유가 형태의 교대 문구에서 확인된 시설 분류를 제한된 시간 동안 유지합니다. 수신하지 않은 가격은 생성하지 않습니다.
- 실제 요금소명/금액 입력 재생으로 아이콘 유지 여부를 검사했습니다. 계기판 시현과 복수 문구 동기화는 추가 실차 확인이 필요합니다.

## 0.1.95

- 도로명·폰 안내 항목 번호가 바뀌어도 회전 종류·방향과 거리 흐름이 같으면 확대 대상을 유지하도록 했습니다.
- 안내 번호나 교대 지명 때문에 형상 조회와 확대 확인이 반복 초기화되는 경로를 보완했습니다.
- 검증된 물리 도로 가지를 사용하는 확대 프레임 조합을 정리했습니다. 진출 고정 도식은 이후 0.1.97에서 다시 보완했습니다.
- 요금소 이름을 표시 프레임 뒤에 전송하고, 폰 안내 소유 중 순정 교차로명이 덮어쓰는 경로를 제한했습니다.

## 0.1.94

- 순정 요금소 처리와 대조해 요금소 아이콘·막대 외에 별도 `displayTG` 표시 상태를 반영했습니다.
- 실제로 수신한 순정 단속 프레임의 사본에서 요금소 표시 상태와 막대만 바꿉니다. 카메라·제한속도·통행료 등 원본 필드는 보존합니다.
- 종료·연결 해제·만료·요금소 이탈 시 각 API의 순정 값을 복원합니다. 실차 요금소 확대 결과는 별도 확인 대상입니다.

## 0.1.93

- CarPlay 안내 구독 중단을 곧바로 경로 종료로 취급하지 않고, 최신 안내의 제한된 유지와 시작 구독 재시도를 추가했습니다. 실제 종료·연결 해제는 별도로 처리합니다.
- 연결 정보 캐시와 같은 상류 도로로 돌아가는 중복 가지 처리를 보완했습니다.
- 일부 삼거리의 추가 가지를 줄이는 검사를 추가했습니다. 연결 그래프의 순환만으로 실제 교통섬이 있다고 단정하지 않습니다.

## 0.1.92

- LX2 PE 기준 엔진 외에 DN8 HEV·K5 DL3 수집본의 검증된 해시를 추가했습니다. 이후 받은 CK PE 수집본도 같은 해시로 확인됐습니다.
- 차종 이름이 아니라 정확한 엔진 프로파일로 조회합니다. 미등록 엔진의 순정 지도 조회는 계속 거부합니다.
- 파일 동일성과 정적 심볼 비교는 차량 전체 기능의 동작 보장이 아니며, 실차 조회·확대 결과와 구분합니다.

## 0.1.91

- `CompoundJunction.draw()`의 분리 클래스 로더 참조로 발생한 CarPlay `IllegalAccessError` 경로를 수정했습니다.
- 도형 해석 코드를 렌더러와 같은 로더 영역으로 분리하고, 획득 계층과는 직렬화된 기본형 데이터로 전달합니다.
- 확대 중 `LinkageError`가 발생하면 해당 확대 인스턴스를 중단하고 일반 TBT로 복귀하도록 CarPlay·AA 방어를 추가했습니다.

## 0.1.90

- 유효한 확대 카운트다운의 최소 막대를 10%로 유지하도록 수정했습니다. 순정 관찰에서 0m에도 최소 한 구간이 남는 동작을 반영했습니다.
- 무효 거리·표시 범위 밖·안내 종료의 숨김 및 순정 복원 경로는 유지했습니다.

## 0.1.89

- Korea Projection의 막대 처리와 순정 API를 비교해, 실제 순정 단속 정보 프레임에 접근 막대를 반영하는 경로를 추가했습니다.
- 정수형·객체형 API의 원본 필드를 복사하고 막대만 변경합니다. 종료·만료 때 원본을 복원하며, 순정 프레임을 받기 전에는 임의로 만들지 않습니다.
- 0.1.87의 자동 테마 재전송 실험은 제거하고 관찰만 남겼습니다.

## 0.1.88

- 짧게 연결된 여러 물리 노드를 조사해 복합 교차로와 회전교차로의 닫힌 연결을 검증하는 시험 경로를 추가했습니다.
- 노드·링크 수와 조사 시간을 제한하고, 열린 연결·복수 순환·불완전 형상·층위 충돌은 거부합니다.
- 물리 도로 그래프 진단 기록을 추가했습니다. 구현 시험 통과가 실제 교통섬 판별이나 모든 회전교차로의 실차 성공을 뜻하지 않습니다.

## 0.1.87

- 순정에서 실제 수신한 현재 부팅의 테마 값만 재사용하는 확대 막대 테마 시험을 추가했습니다. 임의 색상값은 보내지 않았습니다.
- AA 초기화 설정과 순정/폰 출력 관측을 보강했습니다.
- 테마 시험은 막대 문제의 확정 해결이 아니며, 0.1.89에서 자동 재전송을 제거했습니다.

## 0.1.86

- 전방 물리 도로별 고가·지하 속성을 추가 수집하고 새 형상 포맷에서 전달하도록 했습니다. 이전 형상 포맷도 계속 읽습니다.
- 실제 속성·안내 목표·방향이 일치할 때 고가/지하 진입 또는 옆길 확대를 선택하도록 보완했습니다.
- 당시 복합 교차로·회전교차로 전체 연결과 막대 실차 문제는 해결 완료로 분류하지 않았습니다.

## 0.1.85

- AA 회전교차로의 유효 side1 입력과 진입 이벤트, 각도 없는 경우의 대체 처리를 보완했습니다.
- 갈림길을 완만한 좌·우회전 표현으로 바꾸고, 수신한 원시 의미 정보로 방향 누락을 보완했습니다.
- 정밀 각도가 없는 회전에서 같은 쪽의 유일한 출구를 제한적으로 매칭합니다. 여러 출구가 가능하면 거부합니다.
- 명확한 고가·지하 안내에 순정 확대 선택자를 연결했습니다.
- USB 수집에서 동기 IPC 대기를 줄이고 원시 AA 입력·실제 최종 출력 인자의 제한 용량 기록을 추가했습니다.

## 0.1.84

- AA 목적지 접근 안내에서 이전 교차로명 대신 현재 도착지 주변 문구를 갱신하도록 했습니다.
- 고가도로·지하도로 표현을 시설 인식에 추가하고 부정·모호한 문구는 제외했습니다.
- 도형을 확보하지 못한 CarPlay 일반 안내에도 알려진 방향과 거리 막대를 전달합니다.
- 확대 실패 이유를 구분하고 AA 확대 저널의 USB 내보내기를 추가했습니다. 미등록 엔진 강제 로드나 네이티브 패치 소유권 우회는 하지 않았습니다.

## 0.1.83

- USB 로그 내보내기에서 무제한 과거 로그 읽기와 데몬 IPC 의존을 제거하고, 최신 자료를 먼저 제한된 크기로 기록합니다.
- 수집 단계·완료 상태·실행 버전·부팅 ID를 내보내도록 했습니다.
- API 결과 파일 쓰기 실패를 한 번 기록하고 재시도하며, 실패한 사본을 완료로 표시하지 않도록 수정했습니다.

## 0.1.82

- AA 목적지 접근을 도착 완료가 아닌 접근 아이콘112로 처리하도록 수정했습니다. 현재·다음 안내에 함께 적용했습니다.
- 목적지 안내가 시작되면 이전 회전 거리를 지우고 실제 새 거리를 기다립니다. 0m만으로 안내 완료를 만들어 내지 않습니다.

## 0.1.81

- AA 카메라 등 일시적인 방향 없는 알림이 실제 회전 안내를 즉시 대체하는 경로를 제한했습니다.
- 대기 중 알림의 거리도 함께 보류하고 실제 회전 복귀·시간 제한을 처리했습니다.
- 이는 초기 알림 경로의 수정이며, 정상 안내 복귀 뒤 늦게 들어오는 카메라 거리 문제는 1.0.1 후속 수정 대상으로 별도 확인됐습니다.

## 0.1.80

- AA 다음 안내의 메타데이터·거리·종료 표식 수신 순서에 따른 누락을 보완했습니다.
- 현재 안내의 HUD 갱신이 이미 받은 다음 안내 거리를 지우지 않도록 했습니다.
- 실제 두 번째 안내가 있는 경우에만 원시 의미 정보로 보완하고 차선 인코딩 진단을 추가했습니다.

## 0.1.79

- 확대 안내의 앱 허용 목록과 수동 앱 선택을 제거하고 CarPlay·AA가 공통 확대 설정을 사용하도록 했습니다.
- AA 회전·진출입·회전교차로 입력을 공통 렌더러에 맞게 정규화했습니다.
- 활성 안내와 최신 거리 수신이 있는 동안에만 제한된 지도 조회 요청을 갱신합니다. 없는 가지나 모르는 방향은 만들지 않습니다.

## 0.1.78

- 같은 안내의 확인된 형상을 일시적인 조회 누락·거리 흔들림 동안 제한적으로 유지하도록 했습니다. GPS·물리 대상·거리 검사는 유지합니다.
- 막대를 10% 단위로 반올림하고 휴게소 코드를 현재·다음·HUD에서183으로 통일했습니다.
- 중복·과거 시험 설정을 정리하고 회전교차로 방향 확대의 제한된 시험 경로를 추가했습니다.

## 0.1.77

- 현재 연결의 일부 목록 대신 물리 노드의 전체 인접 도로 목록을 사용하도록 보완했습니다.
- 중간 노드를 따라 전방 안내 거리와 가까운 대상을 찾는 제한된 탐색을 추가했습니다. 갈림길이 모호하거나 자료가 불완전하면 일반 TBT를 유지합니다.
- 형상에 안내 대상과 경로 거리를 묶고, 회색 도로와 파란 경로가 같은 방향 구간을 쓰도록 했습니다.
- 활성 안내 중 지도 조회 초기화와 400/1050m 시험 범위 처리를 보완했습니다.

## 0.1.76

- 지도 기반 확대 대상의 확인·유지 상태를 추가해 순간적인 후보 변화로 화면이 전환되는 현상을 줄이도록 했습니다.
- 초기 반복 확인과 근접 구간 형상 유지를 도입했습니다. 이후 0.1.77·0.1.78에서 물리 대상·유지 조건을 추가 보완했습니다.

## 0.1.75

- 활성 CarPlay NAVER/TMAP 안내가 1km 이내일 때 순정 지도 형상을 주기적으로 조회하는 확대 시험을 연결했습니다.
- 중복 JNI 조회를 막고 목표 갱신 주기를 1초로 제한했습니다. 실제 도형·거리·방향이 맞지 않으면 일반 TBT를 유지합니다.
- 요금소 접근 확대 경로를 추가했습니다. 이 단계의 주행 중 반복 조회와 화면 결과는 실차 검증 전이었습니다.

## 0.1.74

- 현재 도로와 연결 도로의 좌표 표본·길이를 읽는 형상 수집 시험을 추가했습니다.
- 작은 현재 부팅 API 결과 파일을 큰 과거 로그 수집과 별도로 먼저 내보내도록 했습니다.
- 보류한 0.1.73 성능 실험을 제외하고 API 조사 경로를 이어갔습니다.

## 0.1.73 — 적용 보류한 성능 실험

- 위치 발행을 낮은 우선순위 작업으로 옮기고, 부팅 직후 조회·큰 로그 수집을 늦추는 로컬 실험을 작성했습니다.
- API 조사를 먼저 진행하라는 요청에 따라 적용을 보류하고 시험 패키지를 0.1.72로 되돌렸습니다. 이후 버전에 이 실험 전체가 포함된 것으로 취급하지 않습니다.

## 0.1.72

- 특정 약한 정리 심볼의 조회 실패에 한해, 검증된 엔진과 실행 영역 안에서만 제한적으로 주소를 해석하는 대체 경로와 진단을 추가했습니다.
- 개발 차량의 정차 시험에서 현재 도로와 연결 목록 반환을 확인했습니다. 연결 개수만으로 교차로 형상이나 전체 ABI 안정성을 확인한 것은 아닙니다.

## 0.1.71

- 구형 Android의 라이브러리 소유 이름 차이를 처리하도록 전체 경로 또는 정확한 이름과 실행 메모리 영역을 함께 검사합니다.
- 임의의 같은 이름 라이브러리나 범위 밖 함수 주소는 계속 거부합니다.

## 0.1.70

- 구형 Android에서 지원되지 않는 `RTLD_NOLOAD` 사용을 제거하고, 이미 로드된 순정 엔진의 심볼만 조회하도록 변경했습니다.
- 함수 소속 라이브러리 검증을 유지하며 새 순정 엔진을 강제로 로드하지 않습니다.

## 0.1.69

- JNI 보조 라이브러리의 `libdl.so` 의존성을 명시해 Android 로드 시 심볼을 찾지 못하던 문제를 보완했습니다.
- 링크 전용 스텁은 배포 파일에 넣지 않고 ARM 의존성·심볼 검사를 추가했습니다.

## 0.1.68

- 루트 전용 모드 경로를 앱에서 직접 로드하던 문제를 수정했습니다.
- 초기화 단계에서 검증한 보조 라이브러리를 앱 전용 경로에 복사하고, 무결성 확인 후 그 사본을 로드합니다. 상위 디렉터리 권한은 완화하지 않습니다.

## 0.1.67

- USB가 연결된 동안 최신 로그를 주기적으로 다시 수집하고 실행 중 수집기·앱 버전과 부팅 상태를 구분하도록 했습니다.
- 순정 API 훅 설치·유효 위치 발행·조회 시작과 실패 이유의 진단을 보강했습니다.

## 0.1.66

- AA 원시 의미 패킷에서 반복되는 다음 단계와 현재 차선을 제한적으로 해석하도록 추가했습니다.
- 실제 수신한 방향·추천 상태만 반영하며, 없는 다음 거리나 포켓 차선을 만들지 않습니다.
- 유효한 원시 차선 프레임이 빈 네이티브 콜백에 지워지는 경로를 보완했습니다.

## 0.1.65

- 순정 GIS 위치 관찰과 현재 도로·즉시 연결 목록의 JNI 시험 경로를 연결했습니다.
- 기본 OFF인 정차 1회 시험, 정확한 엔진 해시 검사와 결과 유효기간 검사를 추가했습니다. 이 단계에서는 전방 교차로 확대를 출력하지 않았습니다.

## 0.1.64

- 휴게소 심볼181/182/183을 동일한 보조 인자로 비교하는 설정을 추가했습니다.
- 현재·다음 안내에 같은 선택을 적용하며, 코드 선택만으로 모든 차량의 심볼 출력이 보장되지는 않습니다.

## 0.1.63

- 확대 거리 정책을 일반400m·고속도로 진출입1050m 또는 속도별100/400/500m 중 선택하도록 추가했습니다.
- 거리 조건 외에 실제 도형·각도 수신 조건을 계속 검사합니다.

## 0.1.62

- 폰에서 받은 교차로 가지·출구 각도를 이용하는 CarPlay NAVER/TMAP 확대 시험을 추가했습니다.
- 앱 이름이 늦게 오는 경우를 위한 수동 앱 선택과 반복 각도 배열 처리를 추가했습니다.
- 속도·각도·방향이 불명확하면 일반 TBT를 유지합니다. 이 단계는 순정 지도 검색 기반 확대가 아닙니다.

## 0.1.61

- 페리 승하선 이미지를 터널로 오인했던 매핑을 제거하고 터널은 문구와 직진 안내로 되돌렸습니다.
- 당시 휴게소 출력을183 기준으로 통일하고 유효 도형을 확보하지 못한 순정 형상 재사용 시험의 기본 활성화를 해제했습니다.

## 0.1.60

- 최신 순정 형상과 폰 안내가 일치할 때 사용하는 CarPlay NAVER/TMAP 확대 시험을 추가했습니다.
- 속도별100/400/500m 조건을 적용했습니다. 후속 실차 자료에서 앱 식별과 순정 형상 확보가 충분하지 않아 이 방식만으로 확대 성공을 확인하지 못했습니다.

## 0.1.59

- 순정 교차로·확대 전환의 진단 수집 경로를 추가했습니다.
- 이 단계의 수집 기능 자체는 확대 안내를 활성화하지 않습니다. 확보한 순정 출력 인자와 화면 관찰을 후속 구현의 비교 자료로 사용했습니다.

## 0.1.58

- Keep CarPlay roundabout entry/exit text and distance live when maneuver types 6/7 omit junction metadata or exit angle. Missing angle uses non-directional type 64, with explicit roundabout text; no exit bearing is invented.
- An explicitly received roundabout exit angle can select a roundabout icon even if the junction flag is absent. Unhandled left-hand-traffic geometry remains non-directional.
- Use the current-maneuver mapping as the ahead-icon fallback, fixing slight-left/right 49/50, sharp turns and end-of-road turns disappearing from the upcoming slot.
- Route-start type 11 also retains text/distance instead of aborting output.
- 카카오내비 회전교차로 진입에서 출력이 멈추는 경로와 다음 안내의 완만한 좌·우회전 변환 누락을 보완했습니다. 각도가 없는 회전교차로는 문구·거리만 유지합니다.
- Recorded-input and startup host regressions pass. Vehicle rendering is not yet validated. Exact underpass artwork still needs received facility text or other verified facility metadata.

This release is a prerelease. The Kakao roundabout and upcoming-turn fallbacks were reproduced from captured CarPlay data, but neither has a post-0.1.58 vehicle confirmation. See [the full release notes](RELEASE-v0.1.58.md) for the CarPlay/Android Auto app matrix, known issues, installation and validation status.

## 0.1.57

- Allow received contiguous upcoming CarPlay maneuvers before the optional source name arrives; preserve active-state, list-count and received-maneuver checks.
- Use an explicitly received current-maneuver distance while waiting for the route-level countdown. Missing distance still waits instead of rendering a fabricated 0.0 km.
- Track maneuver-distance validity and reset it with maneuver state.
- CarPlay 첫 안내의 앱 이름 지연과 초기 거리 대기로 인한 표시 누락을 보완했습니다. 실제 수신 거리만 사용합니다.
- Include Kakao Navi in the received contiguous-maneuver selection: recorded input at 08:32:07 includes upcoming index 1 and its 1600 m distance.
- Seventeen startup regression assertions pass, including the recorded first-route snapshot and Naver's 65 m initial maneuver. Vehicle validation remains pending; absent AA ahead/lane data remains unresolved.

## 0.1.56

- Replay complete Android Auto current-turn and trip data received before active status when guidance becomes active.
- Clear cached route state after navigation ends; distance-only callbacks cannot resurrect the previous turn.
- Add host tests for first-activation ordering, repeated status, and restarting without stale route data.
- AA 시작 전 수신한 안내의 표시 누락을 보완했습니다. 실차 검증은 남아 있습니다.
- Missing AA ahead maneuvers/recommended lanes remain unresolved: latest callbacks contain no ahead events and empty lane data. This release does not fabricate either feature.
- CarPlay first-route source-name gating and initial-distance availability remain separate open issues.

## 0.1.55

- Merge general and highlighted CarPlay lane directions instead of assuming highlighted directions are already in the general list.
- Fix recorded TMAP straight/left and straight/right lanes losing the straight arrow and becoming entirely gray.
- TMAP의 일반 방향과 강조 방향을 합쳐 직좌·직우 복합 차선과 방향별 강조를 보존합니다.
- Pocket markers still require fresh, compatible factory lane hints. No such factory frames were observed during the latest TMAP drive; this release does not fabricate pocket markers.
- Recorded-input host regressions pass; vehicle display validation remains pending.

## 0.1.54

- Fix service-area selection being applied only to the main TBT call. Current, HUD and ahead mappings now use the same selected code.
- Default service-area code is183.
- 본문183·안내 목록181로 불일치하던 회귀 오류를 수정했습니다. 실차 재검증이 필요합니다.

## 0.1.53

- Default CarPlay service-area output is now 182 with baseline auxiliary arguments.
- Added a 183 fallback in the new service_area_display setting. Existing diagnostic selections do not override this new setting.
- 휴게소는 우선182로 시험하고, 미출력 또는 졸음쉼터 그림이면183으로 전환할 수 있습니다.

## 0.1.52

- Added controlled CarPlay service-area argument profiles for codes181/182/183.
- Default test181_aux uses sideStreet65535,direction255,bar15,error-2. These are experimental hypotheses, not a recovered native Java call.
- Capture all nine native TBT API arguments and Binder-proxy transport arguments, with facility text for correlation.
- Added profile range/fallback checks. Vehicle rendering and the auxiliary-argument hypothesis remain unverified.
- 휴게소 추가 인자 비교와 순정 API/Binder 인자9개 진단을 추가했습니다. 실제 그림 표시 여부는 미검증입니다.

## 0.1.51

- Recover CarPlay TMAP lane geometry when only highlighted directions are supplied.
- Restore Android Auto road text from the intact UTF-8 NavigationState packet.
- Remove the failed service-area type 13 trial that opened the junction display.
- Recognize TG suffixes and use domestic TG type 184. Add dump-derived tunnel type 176.
- Extend named overpass/underpass side-road handling to received maneuver types 49/50.
- All changes require vehicle verification. Standalone service-area artwork, Android Auto missing next turns/lanes, and pocket-lane availability remain unresolved.
- TMAP 화살표 누락과 Android Auto 끝글자 손상을 보완하고, 휴게소 유형 13 시험을 제거했습니다. TG·터널·옆길 처리를 추가했습니다. 전체 요구사항 해결은 미완료입니다.

## 0.1.50

- Added a CarPlay service-area cluster type 13 trial, enabled by default and switchable in settings.
- Based on the native SetCaseServiceArea legacy path. The physical cluster symbol is unverified. Native progress and all legacy parameter semantics are not reconstructed.
- HUD and next-turn symbols keep their existing modern encoding.
- CarPlay 휴게소에 기존 방식 유형 13을 시험하는 설정을 추가했습니다. 끄면 유형 181로 복귀합니다. 실차 표시와 기존 방식의 전체 인자 재현은 미확인입니다.

## 0.1.49

- Android Auto ends with cluster type 8, matching the observed LX2 PE native termination sequence.
- Added display protection leases to Android Auto and periodic remaining-distance refresh while the lease integration is active.
- CarPlay TMAP can use the received adjacent maneuver as the next-turn candidate, following its observed contiguous snapshots.
- Preserve supplied lane geometry when all received lane directions are unavailable. Recommendations continue to use received status.
- Added raw Android Auto callback text, lane payloads and native navigation dumps to mod diagnostics.
- Android Auto 종료 로딩, 남은 거리 덮어쓰기, TMAP 다음 안내 및 차선 숨김 처리를 보완했습니다.
- Korean text rendering, service-area rendering, Android Auto TMAP loading and app-specific missing fields remain under diagnosis. Vehicle verification is pending.

## 0.1.48

- Added Android Auto navigation callbacks and the HMG-API AaTurns conversion implementation.
- Added ENUM cluster capability selection, two verified native receiver recipes, and route/connection lifecycle hooks.
- Added an Android Auto TBT toggle, enabled by default.
- Android Auto 길안내 수신·계기판 변환 및 연결 수명주기 처리를 추가했습니다.
- Android Auto는 시험 구현이며 실차 동작 확인이 필요합니다. 휴게소 표시 및 앱별 미해결 증상은 남아 있습니다.
- Third-party attribution is recorded in NOTICE.md.

## 0.1.47

- Wait for a received current-turn distance instead of sending an uninitialized zero. Use the received numeric meter value when the formatted distance is unavailable.
- Refresh the next-maneuver bound when the route count arrives separately from the maneuver list.
- Handle straight maneuver type 3 at a roundabout when a valid exit angle is received.
- Preserve route, trip, source-change, and native-fix records in exported history.
- Initial fixes for reported symptoms. Remaining-distance loss, intermittent pocket markers, service-area rendering, and TMAP/Kakao guidance still require diagnosis. Android Auto TBT remains unimplemented.
- 초기 거리 0 표시와 늦게 도착하는 다음 안내 개수 처리를 보완하고, 출구 각도가 있는 회전교차로 type 3 처리를 추가했습니다.
- 전체 증상 해결 및 실차 검증은 미완료입니다. Android Auto TBT는 미구현입니다.

## 0.1.46

- Removed model, region, and firmware restrictions from both the HMG-API update and NEMESIS installer.
- Restricted the native lane fixes to the verified iAP2 library build. CarPlay guidance continues through the existing HMG-API hooks.
- HMG-API 업데이트와 NEMESIS 최초 설치의 차종·국가·펌웨어 제한을 해제했습니다.
- 검증된 순정 iAP2 라이브러리에서만 네이티브 차선 보정을 적용합니다. CarPlay 길안내는 기존 HMG-API 훅을 사용합니다.

## English overview · 0.1.45

Phone Projection TBT is the new project/mod name. CarPlay uses a shared wired/wireless receiver; Android Auto TBT is planned and is not implemented. Existing ID and signer remain compatible. New log name: `phone-projection-tbt.log`.

Since public 0.1.41: corrected composite lane shapes and per-direction colors, added guarded factory pocket markers, updated highway facility mappings, improved USB diagnostics, and introduced an unverified alternative service-area icon. Overpass/underpass and unprotected-turn attributes are not guessed when absent. Latest rendering changes remain under vehicle verification. See the bilingual [0.1.45 release notes](RELEASE-v0.1.45.md).

## 0.1.45 · 2026-11-09 · Phone Projection TBT

- 프로젝트·모드 표시 이름과 패키지 파일명을 Phone Projection TBT로 변경했습니다.
- 유선·무선 CarPlay를 포함하는 설명으로 정리하고 Android Auto TBT는 지원 예정으로 명시했습니다.
- 진입 클래스와 Java 네임스페이스를 projection / projection.carplay로 정리했습니다.
- 새 USB 로그 이름은 `phone-projection-tbt.log`입니다.
- 기존 설치의 모드 ID, 서명자와 설정 키는 유지합니다.
- 0.1.44의 차선·시설 표시 동작을 유지합니다.

## 0.1.42–0.1.44 · 로컬 시험 빌드

- 순정 리소스와 주행 로그를 기준으로 차선별 색상 및 복합 화살표를 수정했습니다.
- 좌회전·유턴 차선은 같은 주행에서 확보한 순정 조합을 적용했습니다.
- 최신 순정 데이터의 차선 수·방향이 일치할 때 포켓 차선 표시를 보완합니다.
- 휴게소 진출 도식 대신 대체 순정 코드 181을 시험 적용합니다. 단독 심볼인지는 실차 미확인입니다.
- 구분 정보가 없는 고가·지하차도와 비보호 좌회전은 임의로 추정하지 않습니다.
- USB 로그 수집에서 차량에 없는 tail 명령 의존성을 제거했습니다.

## 0.1.41 · 2026-11-08 · 시험판

- 차선의 각 화살표에 2비트 표시 상태를 배정합니다. 회색은 경로에 맞지 않는 방향, 흰색은 주행 가능한 방향, 파란색은 추천 방향입니다. 복합 차선에서 일부 화살표가 사라지거나 잘못 강조되던 처리를 수정했습니다.
- 차선 안내가 계속 유효한 동안 표시와 점유 시간을 갱신해, 최초 표시 후 12초가 지나 사라지던 문제를 수정했습니다.
- 계기판에서 그림이 비어 있던 좌측 고속도로 진입 코드는 표시 가능한 좌측 분기 화살표로 대체합니다.
- 고가차도 진입 및 우측 옆길 문구에 대한 시험 매핑을 포함합니다. 고가차도·옆길 전용 그림은 실차 확인이 필요합니다.
- 순정 내비의 계기판 전송 데이터 및 내부 전달 함수 5종을 관찰합니다. 회전하는 진단 로그를 보관하고 USB 연결 시 기존 TBT 로그와 함께 `stock-guidance.log`로 내보냅니다.

실제 수신 로그의 차선 상태·복합 방향 재현 검사, 컴파일, USB 로그 저장 검사와 서명 검증을 통과했습니다. 0.1.41의 실제 계기판 색상과 표시 지속 여부는 재확인 중입니다.

휴게소 전용 심볼 표시는 미해결입니다. 추가한 내부 전달 함수에서 휴게소 심볼 식별값을 얻을 수 있는지도 확인 중입니다.
