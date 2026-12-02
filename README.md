# Synthetic Image Generation for Small Vision Datasets

적은 수의 실제 이미지(클래스당 약 400장)로 **학습용 합성 이미지를 만들고, 그 이미지를 학습에 써도 되는지 검증하는 파이프라인**을 구현한 프로젝트입니다.
고전적인 Augmentation부터 VAE · GAN(DCGAN, WGAN-GP) · 사전학습 Diffusion(SD-Turbo)까지 생성 방식을 단계적으로 비교하고,
모든 합성 이미지에 **메타데이터 · 자동 QA · 데이터 누수(Leakage) 검사 · Domain Gap 리뷰**를 적용했습니다.

- **데이터**: [Fruits-360](https://www.kaggle.com/datasets/moltean/fruits) `Apple Red 1`, `Banana 1` (100x100, 흰 배경)
- **환경**: Python 3.12 · PyTorch (CUDA, RTX 3060) · diffusers · OpenCV · uv

## 파이프라인

```
Real 이미지 ─▶ Split 고정 (Train / Val / Test, seed 42)
                 │
                 ├─▶ 01 Augmentation (brightness · rotation · blur · noise) ─┐
                 ├─▶ 01 VAE (latent 16/32, epoch 비교)                       │
                 ├─▶ 02 DCGAN / WGAN-GP (Train split으로 학습)               ├─▶ Metadata ─▶ 자동 QA ─▶ Human QA ─▶ 학습 사용 여부 판단
                 └─▶ 02 Diffusion (SD-Turbo, Prompt · Seed · 조명 변형)      │
                                                                             │
                 Leakage 검사 (Train/Val/Test 중복 · 보강 원본 출처) ◀──────┘
```

| 단계 | 폴더 | 내용 |
|---|---|---|
| 1 | [`01_augmentation_vae/`](01_augmentation_vae) | Split 고정, 일반 Augmentation, VAE 학습·평가, QA, Leakage 검사 |
| 2 | [`02_gan_diffusion/`](02_gan_diffusion) | DCGAN · WGAN-GP 학습, SD-Turbo 생성, Domain Gap 리뷰, 합성 이미지 QA |

## 결과

### 1. Augmentation + 자동 QA
Train 419장 → 838장 생성, 자동 QA **838 / 838 PASS**, Leakage **PASS** (Banana: 834 / 834).
Banana는 이미지를 꽉 채우는 길쭉한 형태라 15° 회전 시 끝이 잘려 **10°로 재설정**했습니다.

<img src="docs/images/01_augmentation_qa_apple.jpg" width="420">

### 2. VAE — Loss가 낮아도 생성 품질은 별개
| Epoch | val_loss | 관찰 |
|---|---|---|
| 1 | 0.0882 | 형태 없는 붉은 덩어리 |
| 10 | 0.0085 | 윤곽은 복원, 샘플은 흐릿한 얼룩 |
| 100 | 0.0027 | 복원은 원본에 가깝지만 표면 디테일이 뭉개짐 |

![VAE reconstruction](docs/images/02_vae_reconstruction_e1_vs_e100.jpg)
![VAE samples](docs/images/03_vae_samples_e10_vs_e100.jpg)

### 3. DCGAN vs WGAN-GP
| 데이터 | DCGAN | WGAN-GP |
|---|---|---|
| Apple (15 epoch) | 16장이 거의 같은 이미지 → **Mode Collapse** | 형태는 거칠지만 샘플 다양성 확보 |
| Banana (5 epoch) | D loss 0.009 / G 8.19 → **학습 붕괴**, 노이즈만 생성 | 길쭉한 형태와 색을 먼저 학습 |

![DCGAN vs WGAN-GP (Apple)](docs/images/04_dcgan_vs_wgan_gp_apple.jpg)
![DCGAN vs WGAN-GP (Banana)](docs/images/05_dcgan_vs_wgan_gp_banana.jpg)

### 4. Diffusion (SD-Turbo, 4 steps) — 품질은 높지만 Prompt를 그대로 따르지 않음
같은 Prompt에서 Seed만 바꾸면 구도·배경이 크게 달라지고, Seed를 고정하고 조명 문구만 바꾸면 구도는 유지되고 밝기·반사만 변합니다.
"white background"를 요청해도 **회색 배경**, "a single banana"를 요청해도 **여러 개**가 생성되는 경우가 많아 Human QA가 필수였습니다.

![Diffusion apple](docs/images/06_diffusion_apple_seed_and_lighting.jpg)
![Diffusion banana](docs/images/07_diffusion_banana_seeds.jpg)

### 5. 합성 이미지 QA · 학습 사용 판단
| 데이터 | 자동 QA | Fail 원인 |
|---|---|---|
| Apple | 38 / 40 | 같은 Prompt + 같은 Seed → **픽셀 단위로 동일한 중복 이미지** |
| Banana | 37 / 39 | 동일 |

| 방법 | 학습 데이터 사용 | 이유 |
|---|---|---|
| Augmentation | 사용 | 원본 라벨 유지, QA·Leakage 통과 (brightness로 배경이 회색이 되는 점은 주의) |
| DCGAN | 제외 | Mode Collapse / 학습 붕괴 |
| WGAN-GP | 제외 | 짧은 학습으로는 실제 객체로 보기 어려움 |
| Diffusion | 선별 사용 | 품질은 가장 높지만 개수·배경 조건 위반 샘플 제외 + 배경 보정 필요 |

## 배운 점
- **Split을 먼저 고정하고 Train에만 보강**해야 평가가 공정하다. 보강 이미지마다 원본 hash를 기록해 Leakage를 자동 검사했다.
- **Loss 숫자만으로 생성 품질을 판단할 수 없다.** VAE는 loss가 계속 내려가도 샘플은 흐릿했고, GAN loss는 붕괴 여부만 알려줬다.
- **WGAN-GP는 DCGAN보다 짧은 학습에서 안정적**이었다 (Mode Collapse · Discriminator 압도 현상 없음).
- **Diffusion은 Prompt를 지키지 않는다.** 객체 수·배경 조건 위반과 Real 데이터와의 Domain Gap(회색 배경, 512px 제품 사진 스타일)을 사람이 확인해야 한다.
- **같은 Seed + 같은 Prompt = 같은 이미지.** 재현성은 장점이지만 합성 데이터셋에 중복이 생기므로 해시 기반 중복 검사가 필요하다.

## 실행 방법

```bash
git clone https://github.com/ariuck/synthetic-image-generation.git
cd synthetic-image-generation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
```

데이터와 모델·결과 이미지는 저장소에 포함하지 않습니다. Fruits-360을 내려받아 아래 위치에 두세요.

```
01_augmentation_vae/data/apple/source_train/   ← Training/Apple Red 1
01_augmentation_vae/data/apple/source_test/    ← Test/Apple Red 1
01_augmentation_vae/data/banana/source_train/  ← Training/Banana 1
01_augmentation_vae/data/banana/source_test/   ← Test/Banana 1
```

단계별 실행 명령은 각 폴더의 README에 있습니다: [01](01_augmentation_vae/README.md) → [02](02_gan_diffusion/README.md)

## 저장소 구조

```
├── 01_augmentation_vae/
│   ├── scripts/          00_check_env ~ 07_check_leakage
│   ├── src/common.py
│   ├── reports/          split manifest, metadata, QA, loss CSV, leakage 결과
│   └── EXPERIMENT_NOTES.md
├── 02_gan_diffusion/
│   ├── scripts/          00_check_env ~ 06_synthetic_qa
│   ├── src/common.py
│   ├── reports/          GAN loss, diffusion metadata, domain gap, QA CSV
│   └── EXPERIMENT_NOTES.md
├── docs/images/          README용 대표 결과 이미지
└── requirements.txt
```
