# 03 · Cut-Paste Detection 합성 + YOLO BBox

배경 JPG 위에 투명 객체 PNG를 위치·크기·회전을 바꿔 붙여서 **Detection 학습용 이미지 + YOLO Label + 생성 Metadata**를 함께 자동 생성하고,
BBox 재시각화 · 자동 Label 검사 · Human QA로 검수합니다.

| Source | 원본 | 합성 결과 | 자동 QA | Human QA (승인/검토/거절) |
|---|---|---|---|---|
| `main` | 배경 20, 객체 3 class × 5 | `baseline` 120장 (class별 40) | 120/120 | 20장 검수: 1 / 2 / 17 |
| `challenge` | 배경 10, 객체 3 class × 3 | `rot15` · `rot30` 각 90장 | 90/90 · 90/90 | 15장씩: 4/1/10 · 2/1/12 |

Class ID: `0 drill` / `1 fire_extinguisher` / `2 wet_floor_sign`

## 실행

입력 Source는 Git에 포함하지 않습니다. 아래 구조로 `data/assets/`에 둡니다.

```
data/assets/
├── classes.txt
├── main/{backgrounds, objects/<class>/}
└── challenge/{backgrounds, objects/<class>/}
```

```bash
cd 03_cutpaste_detection
source ../.venv/bin/activate
python scripts/00_check_assets.py --asset-set main
python scripts/01_preview_assets.py --asset-set main
python scripts/02_cutpaste_single.py --asset-set main --background bg_001.jpg \
  --class-name drill --object drill_001.png --scale 0.18 --rotation 10 --x-ratio 0.50 --y-ratio 0.50
python scripts/03_generate_cutpaste_dataset.py --asset-set main --tag baseline \
  --count 120 --seed 42 --scale-min 0.08 --scale-max 0.22 --rotation 15
python scripts/04_visualize_yolo_bbox.py --asset-set main --tag baseline --count 20
python scripts/05_validate_yolo_labels.py --asset-set main --tag baseline
python scripts/06_make_qa_report.py --asset-set main --tag baseline
```

Rotation 비교는 `--asset-set challenge --seed 2026 --count 90`에서 `--tag rot15 --rotation 15` / `--tag rot30 --rotation 30`만 바꿔 실행합니다.
생성 이미지(`dataset/`)와 시각화(`results/`)는 Git에 포함하지 않습니다.

## 기록
- [`EXPERIMENT_NOTES.md`](EXPERIMENT_NOTES.md) — 전체 실험 요약
- [`reports/challenge/rotation_experiment.md`](reports/challenge/rotation_experiment.md) — ±15° vs ±30° 한 변수 실험과 실패 사례 추적
- `reports/<asset_set>/` — `<tag>_metadata.csv`(생성 조건), `<tag>_validation.csv`(자동 QA), `<tag>_human_qa.csv`(Human QA)
