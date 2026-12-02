# 01 · Augmentation + VAE

Fruits-360 `Apple Red 1`과 `Banana 1`로 Split을 고정한 뒤, 일반 Augmentation과 VAE 생성을 비교하고
합성 이미지마다 메타데이터 · 자동 QA · Leakage 검사를 적용합니다.

| 데이터 | Split (Train/Val/Test) | Augmented | VAE |
|---|---|---|---|
| apple | 419 / 73 / 164 | 838 (rot ±10°) | latent 32, epoch 1·5·10·100 비교 |
| banana | 417 / 73 / 166 | 834 (rot ±10°) | latent 32 vs 16 → 32 선택 |

## 실행

```bash
cd 01_augmentation_vae
source ../.venv/bin/activate
python scripts/00_check_env.py
python scripts/01_check_dataset.py --dataset apple
python scripts/02_prepare_split.py --dataset apple
python scripts/03_augment_preview.py --dataset apple
python scripts/04_augment_train.py --dataset apple
python scripts/05_train_vae.py --dataset apple --epochs 10 --latent 32 --eval-split val
python scripts/06_qa_images.py --dataset apple
python scripts/07_check_leakage.py --dataset apple
```

`--dataset banana`로 같은 과정을 반복합니다. 데이터(`data/`), 모델(`models/`), 결과 이미지(`results/`)는 Git에 포함하지 않습니다.

## 기록
- [`EXPERIMENT_NOTES.md`](EXPERIMENT_NOTES.md) — Apple · Banana 실험 요약
- [`reports/banana/banana_experiment.md`](reports/banana/banana_experiment.md) — Banana 상세 기록 (회전 각도 · latent 선택 근거)
- `reports/<dataset>/` — split manifest, synthetic metadata, QA, VAE loss, leakage 결과
