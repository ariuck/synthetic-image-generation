# Subject 11 · Day 02 — DCGAN · WGAN-GP · Diffusion

1일차 Train 데이터로 DCGAN과 WGAN-GP를 학습하고, 사전학습 SD-Turbo로 Prompt·Seed 기반 이미지를 생성해 Real과 비교·검수합니다.

| 구분 | DCGAN | WGAN-GP | Diffusion (sd-turbo) | Auto QA |
|---|---|---|---|---|
| apple | 15 epoch | 15 epoch | seed 42, 100~103, 102 조명 3종 | 38/40 |
| banana | 5 epoch | 5 epoch | seed 300~303, 300 조명 3종 | 37/39 |

```bash
cd ~/ai_vision/subject11_synthetic_data/day02_generative_models
source ../.venv/bin/activate
export DIFFUSION_MODEL_ID="stabilityai/sd-turbo"
python scripts/00_check_day02.py --dataset apple
python scripts/01_train_dcgan.py --dataset apple --epochs 15
python scripts/02_train_wgan_gp.py --dataset apple --epochs 15
python scripts/03_compare_gan_results.py --dataset apple
python scripts/04_diffusion_generate.py --dataset apple \
  --prompt "a single red apple on a clean white background, centered object, realistic product photography, neutral lighting" \
  --seed 100 --steps 4 --guidance 0.0 --count 4 --tag same_prompt
python scripts/05_domain_gap_review.py --dataset apple
python scripts/06_synthetic_qa.py --dataset apple
```

QA Fail은 같은 Prompt+Seed로 생성된 중복 이미지입니다.
기록: `day02_notes.md`, `reports/banana/challenge_notes.md`
