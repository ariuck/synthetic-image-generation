# 실험 기록 — Cut-Paste Detection 합성 + YOLO BBox

## Source
- `main`: 배경 JPG **20장**, 투명 객체 PNG **15장** (`drill` · `fire_extinguisher` · `wet_floor_sign`, 각 5장)
- `challenge`(홀드아웃 Source): 배경 **10장**, 객체 **9장** (각 3장) — main과 다른 배경·객체 시점
- Class ID 고정: `0 drill` / `1 fire_extinguisher` / `2 wet_floor_sign` (`classes.txt` 줄 순서)
- 입력 검사(`00_check_assets.py`): 수량 · 배경 읽기 · Alpha(투명+불투명 픽셀 존재) 모두 **READY**

## 1. Single Cut-Paste
| Source | 조건 | Pixel BBox | YOLO Label |
|---|---|---|---|
| main `bg_001` + `drill_001` | scale 0.18, rot 10°, 중앙 | (692, 284, 927, 796) | `0 0.499691 0.500000 0.145062 0.474074` |
| challenge `bg_001` + `wet_floor_sign_001` | scale 0.18, rot 15°, (0.30, 0.65) | (467, 302, 862, 916) | `2 0.340420 0.563889 0.202357 0.568519` |

투명 여백 제거 → Scale → Rotation → 여백 재제거 → 배치 순서라서, BBox가 회전된 객체를 빈틈없이 감싸는 것을 재시각화로 확인했다.

## 2. Batch 생성 (`main` / `baseline`)
- **120장**, Class별 **40장** 균형, Seed 42, Scale 0.08~0.22, Rotation ±15° (smoke test 6장 먼저 실행)
- 이미지와 같은 이름의 YOLO TXT + `reports/main/baseline_metadata.csv`(배경·객체·scale·rotation·위치·BBox·seed) 저장
- Automatic QA(`05_validate_yolo_labels.py`): **120 / 120 PASS** — 파일 대응, Class ID, 좌표 범위 `0~1`, 크기 > 0
- Metadata 추적 예: `synthetic_00023.jpg` → `bg_015.jpg` + `wet_floor_sign_003.png`, 요청 scale 0.12645 → 적용 0.12593, rotation -7.347°, BBox (579, 1360, 716, 1575), sample seed 4200022

## 3. Human QA (재시각화 20장)
| 승인 | 추가 검토 | 거절 |
|---|---|---|
| 1 | 2 | 17 |

- BBox 정확도와 객체 테두리는 20장 모두 문제 없음
- 거절 사유 대부분은 **배경과 객체의 맥락 불일치**: 하늘·항공 사진·질감·정물 사진 위에 공구가 떠 있거나, 주변 사물 대비 크기가 맞지 않음
- 배경을 무작위로 고르기 때문에 배경별 사용 횟수가 2~10회로 고르지 않고, 위치는 화면 전체(x 0.0~0.99, y 0.01~1.0)에 퍼져 **바닥이 아닌 곳에도 배치됨**

## 4. Rotation 실험 (`challenge`, ±15° vs ±30°)
상세 비교와 실패 사례 추적: [`reports/challenge/rotation_experiment.md`](reports/challenge/rotation_experiment.md)

| 항목 | ±15° | ±30° |
|---|---|---|
| Automatic QA | 90 / 90 PASS | 90 / 90 PASS |
| Human QA (15장) 승인 / 검토 / 거절 | 4 / 1 / 10 | 2 / 1 / 12 |
| 평균 BBox 넓이 | 101,790 px² | 109,960 px² (+8%) |

→ **±15° 선택**. 서 있어야 하는 소화기·표지판이 ±30°에서는 넘어지는 각도로 보이고, BBox에 배경이 더 많이 섞인다.

## 결론
- Cut-Paste는 **이미지와 정답 BBox를 동시에 자동 생성**할 수 있고, BBox·YOLO 형식 오류는 0건이었다.
- 하지만 **Automatic QA 통과 ≠ 학습 사용 가능**. 자동 검사는 Label 형식만 보고, 배경 맥락·크기·접지·회전의 현실성은 사람이 봐야 했다 (main 20장 중 승인 1장).
- 개선 방향: 작업 현장 배경만 사용, 바닥 영역(ROI)에만 배치, 배경 원근에 맞춘 scale, 클래스별 회전 범위(드릴은 자유, 표지판·소화기는 작게), 그림자·색 보정.
