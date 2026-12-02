# Rotation 한 변수 실험 — ±15° vs ±30° (challenge Source)

## 1. 입력 데이터
- Background: 10장 (`challenge/backgrounds`, main과 다른 장면)
- Object: 9장 — `drill` 3 / `fire_extinguisher` 3 / `wet_floor_sign` 3
- Class ID: 0 drill / 1 fire_extinguisher / 2 wet_floor_sign

## 2. Single Cut-Paste
- Background / Object: `bg_001.jpg` + `wet_floor_sign_001.png` (scale 0.18, rotation 15°, x 0.30, y 0.65)
- YOLO Class ID: 2
- Pixel BBox: (467, 302, 862, 916)
- YOLO Label: `2 0.340420 0.563889 0.202357 0.568519`
- 확인 결과: BBox가 표지판을 빈틈없이 감쌈. 수술실 바닥 위에 선 위치는 자연스럽지만 표지판이 장비보다 크게 합성됨

## 3. 두 Rotation 실험
| 항목 | ±15° (`rot15`) | ±30° (`rot30`) |
|---|---|---|
| 생성 장수 | 90 | 90 |
| Class별 개수 | 30 / 30 / 30 | 30 / 30 / 30 |
| Automatic QA PASS / FAIL | 90 / 0 | 90 / 0 |
| 직접 검수한 이미지 수 | 15 | 15 |
| Human QA 승인 / 추가 검토 / 거절 | 4 / 1 / 10 | 2 / 1 / 12 |
| 실제 회전각 평균 / 최대 (절댓값) | 7.89° / 14.85° | 15.77° / 29.70° |
| 평균 BBox 넓이 | 101,790 px² | 109,960 px² |

## 4. 한 변수 실험 확인
- 유지한 조건: Seed 2026, 생성 수 90, Scale 0.08~0.22, 배경·객체 선택, 위치, scale, sample seed
- 변경한 조건: Rotation 범위 ±15° → ±30°
- Metadata 비교 결과: `Non-rotation conditions same: True`
- 차이: 같은 난수(`rotation_unit`)에 범위만 곱하므로 **같은 파일의 회전각이 정확히 2배**가 됨 (예: #00013 14.07° → 28.14°). 회전이 커질수록 축 정렬 BBox가 넓어져, 특히 drill(+14%)과 wet_floor_sign(+8%)의 BBox가 커졌고 객체 주변 배경이 더 많이 포함됨

## 5. 실패 사례 추적
- 파일 / 실험: `synthetic_00013.jpg` / `rot30`
- 눈으로 확인한 문제: 도로 옆에 선 미끄럼 주의 표지판이 28° 기울어, 실제로는 서 있을 수 없는 각도
- Metadata: `bg_004.jpg` + `wet_floor_sign_002.png`, scale 0.09315(적용 0.09259), rotation 28.139°, 위치 (0.892, 0.486), BBox (824, 700, 981, 882) — rot15는 같은 위치에 14.07°, BBox (848, 698, 978, 883)
- 원인: 바닥에 서는 객체에도 드릴과 같은 회전 범위를 적용했기 때문. 위치는 도로 위로 맞았지만 각도가 현실과 맞지 않음
- 같은 원인의 다른 예: `rot30` #00011 소화기 22° (사람들 옆에서 쓰러지는 모습), #00002 소화기 -18°

## 6. 결론
- 더 적절한 Rotation 범위: **±15°**
- 이유: 객체 방향 다양성은 ±30°가 크지만, 승인 가능한 이미지가 4장에서 2장으로 줄었고 거절 사유가 "회전 각도 비현실"로 늘어남. BBox도 배경을 더 많이 포함함
- Automatic QA만으로 부족한 이유: 두 실험 모두 90/90 PASS로 같았음. 자동 검사는 Label 형식·좌표 범위만 보고, 객체가 넘어진 각도인지·공중에 떠 있는지는 판단하지 못함
- 다음 개선: 클래스별 회전 범위 분리 (drill은 넓게, fire_extinguisher·wet_floor_sign은 ±5~10°), 배경의 바닥 영역에만 배치
