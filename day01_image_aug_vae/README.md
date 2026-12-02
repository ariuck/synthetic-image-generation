# Subject 11 · Day 01 — Augmentation + VAE

Fruits-360 `Apple Red 1`(본 실습)과 `Banana 1`(Mini Challenge)로 일반 Augmentation과 VAE 생성을 비교합니다.

| 구분 | Split (Train/Val/Test) | Augmented | VAE |
|---|---|---|---|
| apple | 419 / 73 / 164 | 838 (rot ±10°) | latent 32, epoch 1·5·10·100 비교 |
| banana | 417 / 73 / 166 | 834 (rot ±10°) | latent 32 vs 16 → 32 선택 |

```bash
cd ~/ai_vision/subject11_synthetic_data/day01_image_aug_vae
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

데이터(`data/`), 모델(`models/`), 결과 이미지(`results/`)는 Git에 올리지 않습니다.
기록: `day01_notes.md`, `reports/banana/challenge_notes.md`
