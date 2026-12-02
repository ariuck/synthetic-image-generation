# 02 · DCGAN · WGAN-GP · Diffusion

`01_augmentation_vae`에서 고정한 Train split으로 DCGAN과 WGAN-GP를 학습하고,
사전학습 SD-Turbo로 Prompt · Seed 기반 이미지를 생성해 Real과 비교(Domain Gap)하고 검수(QA)합니다.

| 데이터 | DCGAN | WGAN-GP | Diffusion (sd-turbo) | 자동 QA |
|---|---|---|---|---|
| apple | 15 epoch | 15 epoch | seed 42, 100~103, seed 102 조명 3종 | 38/40 |
| banana | 5 epoch | 5 epoch | seed 300~303, seed 300 조명 3종 | 37/39 |

## 실행

`01_augmentation_vae`의 Split까지 먼저 실행해야 합니다.

```bash
cd 02_gan_diffusion
source ../.venv/bin/activate
export DIFFUSION_MODEL_ID="stabilityai/sd-turbo"
python scripts/00_check_env.py --dataset apple
python scripts/01_train_dcgan.py --dataset apple --epochs 15
python scripts/02_train_wgan_gp.py --dataset apple --epochs 15
python scripts/03_compare_gan_results.py --dataset apple
python scripts/04_diffusion_generate.py --dataset apple \
  --prompt "a single red apple on a clean white background, centered object, realistic product photography, neutral lighting" \
  --seed 100 --steps 4 --guidance 0.0 --count 4 --tag same_prompt
python scripts/05_domain_gap_review.py --dataset apple
python scripts/06_synthetic_qa.py --dataset apple
```

자동 QA의 Fail은 같은 Prompt + Seed로 생성된 중복 이미지입니다.
CSV에는 경로가 프로젝트 루트 기준 상대 경로로 기록됩니다.

## 기록
- [`EXPERIMENT_NOTES.md`](EXPERIMENT_NOTES.md) — Apple · Banana 실험 요약
- [`reports/banana/banana_experiment.md`](reports/banana/banana_experiment.md) — Banana 상세 기록 (Seed 선택 · 학습 사용 판단)
- `reports/<dataset>/` — GAN loss, 생성 metadata, domain gap 리뷰, 합성 QA 결과
