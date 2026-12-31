# HMG Phone Projection TBT 1.0.19

[English](README.en.md) · [다운로드](https://github.com/ch0iiih/HMG_Phone_Projection_TBT/releases/tag/v1.0.19) · [호환성](COMPATIBILITY.md) · [Wiki](https://github.com/ch0iiih/HMG_Phone_Projection_TBT/wiki)

Hyundai/Kia Gen5W에서 CarPlay·Android Auto 내비게이션 안내를 계기판과 HUD로 전달하는 HMG-API 모드입니다. 현재·다음 방향, 거리, 도로명, 목적지와 앱이 제공하는 차선 안내를 처리합니다. 순정 지도 정보를 이용하는 교차로 확대 안내는 선택 가능한 시험 기능입니다.

## 교차로 확대 안내 개선

- 교통섬을 왼쪽에 두고 우회전하는 경우, 순정 지도에서 먼저 갈라지는 전용도로가 우회전 출구에 연결된 것으로 확인되면 첫 분기 방향을 표시합니다.
- 고속도로 진입 램프는 진출로와 구분합니다. 진행 방향과 일치하는 두 갈래 분기가 확인될 때 확대하며, 도식이 바뀌면 다시 확인한 뒤 표시합니다.
- 회전교차로는 원형 도로에 연결된 지점과 분리된 도로가 다시 만나는 지점을 기준으로 가지 방향을 계산합니다.
- 1.0.13~1.0.18 시험판에서 개선한 로그 복사와 차선 진단, 고가차도 진입 구분, 요금소 중복 출력 억제, 다음 안내로 전환될 때 이전 거리 사용 방지도 포함했습니다.

확대 안내는 선택형 시험 기능입니다. 도로 연결 정보가 부족하면 일반 화살표나 출구 방향만 표시될 수 있습니다. 호스트 테스트와 일부 주행 기록 재생을 마쳤으며 1.0.19의 실차 화면은 아직 확인하지 못했습니다.

[Changelog](CHANGELOG.md) · [Release notes](RELEASE-v1.0.19.md)

## 설치와 업데이트

HMG-API 1.0.2 이상 및 차량에 맞는 맵이 필요합니다. `Hooks on (map checked)`를 확인해 주세요.

| 용도 | 파일 및 방법 |
| --- | --- |
| 기존 설치 업데이트 | `phone-projection-tbt-1.0.19.zip`을 풀지 않고 USB `HMGAPI/updates/`에 넣어 주세요. |
| 처음 설치 | `phone-projection-tbt-1.0.19-usb-install.zip`을 풀고, `NEMESIS.data`와 안쪽 애플리케이션 ZIP을 USB 최상위에 함께 넣어 주세요. 안쪽 ZIP은 풀지 마세요. |
| NEMESIS 애플리케이션 패키지 | `phone-projection-tbt-1.0.19-nemesis-package.zip` |
| 공개 소스 / 무결성 확인 | `phone-projection-tbt-1.0.19-source.zip` / `phone-projection-tbt-1.0.19-SHA256SUMS.txt` |

[릴리즈 다운로드](https://github.com/ch0iiih/HMG_Phone_Projection_TBT/releases/tag/v1.0.19)에서 받아 적용·재시작해 주세요. Korea Projection 등을 함께 사용하면 중복 TBT 전송 기능은 꺼 주세요. [자세한 설치 안내](https://github.com/ch0iiih/HMG_Phone_Projection_TBT/wiki/Installation)

## 설정

- **Android Auto 길안내:** AA TBT 사용 여부를 선택합니다.
- **CarPlay / Android Auto 확대 안내 · 시험:** 지도 형상과 현재 안내가 대응하는 구간에서 확대를 표시합니다.
- **확대 안내 시작 거리:** 일반 도로400m / 고속도로 진출입1050m 또는 속도별 기준을 선택합니다. 이 값은 상한이며, 형상이 확인되지 않은 구간에서는 일반 안내를 유지합니다.
- **요금소 접근 표시 · 시험:** 요금소로 식별된 안내의 표시 상태와 거리 막대를 처리합니다.
- **도착 예정 시간 표시:** 12시간·24시간·차량 설정 중 선택합니다. 적용·재시작이 필요합니다.

`H:MM/HH:MM`의 앞자리 0과 `90.0km`의 `.0` 제거는 현재 지원하지 않습니다. 10km 이상은 정수 수치를 보내지만 차량이 소수점 한 자리를 표시할 수 있습니다.

## 호환성과 검증

[차량별 확인 범위](COMPATIBILITY.md)에 사용자 확인과 남은 검증 항목을 구분했습니다. K8 GL3 HEV의 AA 계기판 확대·HUD 표시 제보를 추가했습니다. 일반 릴리즈가 모든 차종·앱·확대 도형의 검증 완료를 뜻하지는 않습니다.

1.0.19는 Java 44개·Python 21개 검사를 통과했습니다. D8·서명·ZIP·생성 레이아웃도 검증했습니다. 호스트 검사는 실차 화면 검증을 대신하지 않습니다.

## 로그와 소스

문제 재현 전 USB 최상위에 `TBT-LOGS` 폴더를 만들고 차량에 연결해 주세요. 재현 뒤 생성된 **폴더 전체**를 수집하고, 앱·연결 방식·발생 시각을 함께 기록해 주세요. [로그 안내](https://github.com/ch0iiih/HMG_Phone_Projection_TBT/wiki/Logs-and-Issue-Reporting)

[빌드 방법](BUILD.md) · [외부 코드 고지](NOTICE.txt). AGPL-3.0으로 배포합니다. 순정 엔진·차량 원본 로그·펌웨어·서명 개인키는 포함하지 않습니다. 프로젝트 JNI 보조 라이브러리 소스는 `navigation-api/native`에 있습니다.
