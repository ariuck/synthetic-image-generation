# 실험 기록 — DCGAN · WGAN-GP · Diffusion

## 환경
- 공통 `.venv` (Python 3.12) + diffusers 0.43 / transformers 5.25 / accelerate 1.16, RTX 3060 CUDA
- Diffusion Model: `stabilityai/sd-turbo` (steps 4, guidance 0.0, 512x512)
- 학습 데이터: `01_augmentation_vae`에서 고정한 Train split — Apple 419장, Banana 417장

## Apple (15 Epoch)
| 모델 | Epoch | 마지막 Loss | 결과 관찰 |
|---|---|---|---|
| DCGAN | 15 | D 0.727 / G 4.879 | 16장이 거의 같은 둥근 붉은 덩어리 → **Mode Collapse 의심** |
| WGAN-GP | 15 | C -14.38 / G -19.76 | 형태가 제각각이고 다양성은 더 높지만 찌그러진 모양 다수 |
| SD-Turbo | 학습 없음 | – | 사과 한 개가 선명하게 생성. 단, 배경이 흰색이 아니라 **회색 그라데이션** |

- Seed 100~103 (같은 Prompt): 사과 모양·꼭지·배경이 Seed마다 달라짐
- Seed 102 고정 + 조명만 변경 (neutral / dim / strong): 구도는 같고 밝기·반사·꼭지 모양 정도만 바뀜
- Automatic QA: **38 / 40 PASS** — 실패 2건은 `neutral_light_seed102`와 `same_prompt_seed102`가
  **같은 Prompt + 같은 Seed라 완전히 같은 이미지**로 생성된 중복 (Seed 재현성 확인)
- Domain Gap: Real 10 / DCGAN 16 / WGAN-GP 16 / Diffusion 8 → `reports/apple/domain_gap_review.csv`
  Real(Fruits-360)은 흰 배경 100x100, Diffusion은 회색 배경·그림자가 있는 제품 사진 스타일

## Banana (5 Epoch, 새 클래스 일반화 실험)
| 비교 항목 | DCGAN | WGAN-GP |
|---|---|---|
| 바나나 색 | 없음 (알록달록한 격자 노이즈) | 일부 (어두운 황갈색) |
| Banana 형태 | 없음 | 가로로 긴 얼룩 |
| 다양성 / 반복 | 모든 샘플이 같은 노이즈 | 크기·위치가 조금씩 다름 |
| Loss | D 0.009 / G 8.19 → Discriminator가 압도 | C -103.5 / G -25.3 |

- 5 Epoch에서는 **WGAN-GP가 대략적인 길쭉한 형태와 색을 먼저 학습**했고 DCGAN은 학습이 무너짐
  (GPU 비결정성 때문에 재학습마다 Loss 값은 조금씩 다르지만 이 경향은 같음)
- Diffusion Seed 300~303: 네 장 모두 "single banana" 조건을 완전히 만족하지 못함
  (300: 두 개가 겹침 / 301·303: 여러 개 / 302: 과도한 클로즈업)
  → 가장 중앙에 정리된 **Seed 300을 기준으로 선택**
- Seed 300 + 조명 3종: 구도 동일, 그림자·하이라이트만 약간 변화
- Automatic QA: **37 / 39 PASS** — 실패 2건은 Apple과 같은 Seed 중복

## 결론
- GAN은 짧은 학습에서 Mode Collapse·학습 붕괴가 쉽게 생기고, WGAN-GP가 더 안정적
- Diffusion은 품질이 높지만 Prompt를 그대로 따르지 않음 (흰 배경·한 개 조건 위반) → **Human QA 필수**
- 같은 Seed + 같은 Prompt는 같은 이미지 → 중복 검사가 필요
