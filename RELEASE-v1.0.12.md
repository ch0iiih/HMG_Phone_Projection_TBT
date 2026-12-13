# Phone Projection TBT 1.0.12

1.0.6~1.0.12의 수정과 진단 보강을 모은 릴리즈입니다. **최신 차선 수신 수정은 호스트·ARM 재현 검사를 통과했으며 실제 차량 재확인은 남아 있습니다.** 교차로 확대 안내는 선택 가능한 시험 기능입니다.

## 변경 사항

- **여러 차선 수신 누락 수정:** 원본 진단 정보가 뒤 차선의 표시 버퍼 공간을 차지하던 경로를 제거했습니다. 표준 차선 정보와 원본 로그를 분리했습니다.
- **차선 초기화 복구:** 네이티브 변환 함수와 Java 검증 위치의 불일치를 수정하고 빌드 결과에서 위치·해시를 생성하도록 했습니다.
- **안내 전환 거리 혼입 수정:** 휴게소 등의 짧은 거리나 `0m`가 다음 요금소 안내에 붙어 확대가 잠깐 뜨는 경로를 보완했습니다.
- **회전교차로 심볼 보완:** 명시적인 회전교차로에서 일부 회전 유형이 각도별 심볼 선택을 건너뛰던 분기를 보완했습니다. 각도가 없으면 방향을 만들지 않습니다.
- **지도 속성 기반 진출로 분류:** 본선과 연결로 속성이 확인되는 단일 교차점에서 순정 좌우 진출로 도식을 선택하는 경로를 추가했습니다.
- **짧은 TBT 소실 방지:** 최근 CarPlay 안내 중 순정 내비의 지우기 명령이 끼어드는 것을 최종 전송 지점에서도 제한합니다. 실제 종료·도착은 유지합니다.
- `lane-patch-status.txt`, `lane-wire.log`, `lane_transport` 진단을 추가했습니다. 색상은 실제 수신 상태를 사용합니다.

[버전별 전체 변경 이력](CHANGELOG.md)에 로컬 시험 버전과 후속 수정 사항을 모두 기록했습니다.

## 설치

- **기존 설치:** `phone-projection-tbt-1.0.12.zip`을 풀지 않고 USB `HMGAPI/updates/`에 넣어 업데이트·재시작해 주세요.
- **처음 설치:** `phone-projection-tbt-1.0.12-usb-install.zip`을 풀고, `NEMESIS.data`와 안쪽 `phone-projection-tbt-1.0.12-nemesis-package.zip`을 USB 최상위에 함께 넣어 주세요. 안쪽 ZIP은 풀지 마세요.
- **NEMESIS 애플리케이션 패키지:** `phone-projection-tbt-1.0.12-nemesis-package.zip`입니다.
- HMG-API 1.0.2 이상 및 차량에 맞는 맵과 `Hooks on (map checked)`가 필요합니다. 함께 쓰는 NEMESIS/HMG-API 버전의 상호 요구 조건도 따라 주세요.
- 기존 모드 ID·서명자를 유지합니다. 다른 프로젝션 모드의 중복 TBT 전송은 꺼 주세요.

## 검증과 남은 확인

Java 44개·Python 13개 검사, ARM 단일 그룹 1,280조합·다차선 전체 메시지 288조합, 순정 Parcel 값 보존 및 서명·ZIP·레이아웃 검사를 통과했습니다. 기존 버전의 다차선 버퍼 누락과 패치 위치 불일치를 재현했습니다.

이 결과는 모든 차량의 화면·추천 색상·교차로 도형 검증을 의미하지 않습니다. 원본에서 흰색/파란색 상태를 구분하지 않거나 출구 각도·지도 속성이 부족한 경우 없는 정보를 추정하지 않습니다. 확대는 유효한 데이터가 있는 구간에서만 표시합니다.

[호환성](COMPATIBILITY.md) · [로그 안내](https://github.com/ch0iiih/HMG_Phone_Projection_TBT/wiki/Logs-and-Issue-Reporting). 공개 게시 전 차량 로그의 위치·개인 정보를 확인해 주세요. 배포 파일에는 순정 엔진·차량 원본 로그·개인키를 넣지 않았습니다.

## English

This release combines changes since 1.0.5: protect lane packet capacity from diagnostic metadata, repair native lane initialization, isolate maneuver countdown ownership, expand supported rotary icon fallbacks, classify verified stock-link exits, and suppress interleaved factory clears during active CarPlay guidance. Raw wire diagnostics are logged separately from display packets. The latest lane fix still needs vehicle confirmation; optional enlargement remains experimental. Existing mod identity and signer are preserved.
