# Synthetic Image Generation for Small Vision Datasets

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-CUDA-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)
![diffusers](https://img.shields.io/badge/diffusers-SD--Turbo-FFD21E?style=flat-square&logo=huggingface&logoColor=black)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=flat-square&logo=opencv&logoColor=white)
![YOLO](https://img.shields.io/badge/YOLO_Label-111F68?style=flat-square&logo=yolo&logoColor=white)

> [포트폴리오 홈](https://github.com/ariuck) · 관련: [OpenCV 머신비전 (Cut-Paste 결함 합성 · Few-shot)](https://github.com/ariuck/subject9_machinevision)

**목차** — [파이프라인](#파이프라인) · [결과](#결과) · [배운 점](#배운-점) · [실행 방법](#실행-방법) · [저장소 구조](#저장소-구조)

| 핵심 결과 | |
|---|---|
| 생성 방식 5가지 비교 | Augmentation · VAE · DCGAN · WGAN-GP · SD-Turbo — 학습 데이터로 쓸지 방식별로 판단 |
| 자동 QA + Leakage | Augmentation 838 / 838 PASS, 원본 hash 기반 split 누수 검사 PASS |
| Detection 합성 | Cut-Paste로 이미지 + YOLO Label 120장 자동 생성, Label 검사 120 / 120 PASS |
| Human QA로 드러난 문제 | 자동 검사는 모두 통과했지만 사람 검수 승인 1 / 20 → 장면 맥락 조건의 필요성 확인 |

적은 수의 실제 이미지(클래스당 약 400장)로 **학습용 합성 이미지를 만들고, 그 이미지를 학습에 써도 되는지 검증하는 파이프라인**을 구현한 프로젝트입니다.
고전적인 Augmentation부터 VAE · GAN(DCGAN, WGAN-GP) · 사전학습 Diffusion(SD-Turbo)까지 생성 방식을 단계적으로 비교하고,
**Cut-Paste 합성으로 Detection용 이미지와 YOLO BBox Label을 함께 자동 생성**하는 단계까지 확장했습니다.
모든 합성 이미지에 **메타데이터 · 자동 QA · 데이터 누수(Leakage) 검사 · Domain Gap 리뷰 · Human QA**를 적용했습니다.

- **데이터**: [Fruits-360](https://www.kaggle.com/datasets/moltean/fruits) `Apple Red 1`, `Banana 1` (100x100, 흰 배경) /
  Cut-Paste용 배경 JPG + 투명 객체 PNG 3 class (`drill`, `fire_extinguisher`, `wet_floor_sign`)
- **환경**: Python 3.12 · PyTorch (CUDA, RTX 3060) · diffusers · OpenCV · uv

## 파이프라인

```mermaid
flowchart TB
    subgraph src["Source"]
        real[Real 이미지<br/>Fruits-360 Apple · Banana]
        assets[배경 JPG +<br/>투명 객체 PNG]
    end

    split[Split 고정<br/>Train · Val · Test<br/>seed 42]

    subgraph gen["Generation"]
        direction LR
        aug[01 Augmentation<br/>brightness · rotation · blur · noise]
        vae[01 VAE<br/>latent 16 / 32]
        gan[02 DCGAN · WGAN-GP<br/>Train split 학습]
        diff[02 Diffusion<br/>SD-Turbo · Prompt · Seed]
        cp[03 Cut-Paste<br/>위치 · 크기 · 회전]
    end

    subgraph rec["Record"]
        meta[Metadata CSV<br/>원본 hash · 조건 · seed]
        yolo[YOLO Label<br/>class xc yc w h]
    end

    subgraph qa["Validation"]
        direction LR
        leak[Leakage 검사<br/>split 중복 · 보강 원본 출처]
        auto[자동 QA<br/>파일 · 해시 중복 · Label 형식]
        gap[Domain Gap 리뷰<br/>Real vs Synthetic]
        bbox[BBox 재시각화]
        human[Human QA<br/>approved · needs_review · rejected]
    end

    decide{학습 데이터<br/>사용 여부}

    real --> split --> aug & vae & gan
    assets --> cp
    aug & vae & gan & diff --> meta
    cp --> meta & yolo
    split -.-> leak
    meta --> auto
    yolo --> bbox --> auto
    meta --> gap
    auto & gap & leak --> human --> decide
```

| 단계 | 폴더 | 내용 |
|---|---|---|
| 1 | [`01_augmentation_vae/`](01_augmentation_vae) | Split 고정, 일반 Augmentation, VAE 학습·평가, QA, Leakage 검사 |
| 2 | [`02_gan_diffusion/`](02_gan_diffusion) | DCGAN · WGAN-GP 학습, SD-Turbo 생성, Domain Gap 리뷰, 합성 이미지 QA |
| 3 | [`03_cutpaste_detection/`](03_cutpaste_detection) | Cut-Paste로 Detection 이미지 + YOLO BBox 자동 생성, Label 검사, Human QA, Rotation 비교 실험 |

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

### 6. Cut-Paste Detection 합성 — 이미지와 정답 BBox를 동시에 생성
투명 객체 PNG의 여백을 잘라내고 Scale → Rotation → 여백 재제거 → 배치 순서로 붙이면, 프로그램이 붙인 위치와 최종 크기로
Pixel BBox를 계산하고 YOLO 형식(`class xc yc w h`, 0~1 정규화)으로 저장합니다. 생성 조건(배경·객체·scale·rotation·위치·seed)은 Metadata CSV에 남겨 어떤 이미지든 다시 추적할 수 있습니다.

![Cut-Paste source and single](docs/images/08_cutpaste_source_and_single.jpg)

`main` Source로 120장(class별 40장)을 생성했고, YOLO Label 자동 검사는 **120 / 120 PASS**였습니다.
하지만 재시각화한 20장을 직접 검수하면 **승인 1 · 추가 검토 2 · 거절 17** — BBox는 모두 정확했지만, 무작위 배경(하늘·항공 사진·정물) 위에 공구가 떠 있거나 크기가 맞지 않았습니다.

![Cut-Paste baseline samples](docs/images/09_cutpaste_baseline_samples.jpg)

**Rotation 한 변수 실험** (별도 challenge Source, 회전 범위 외 조건 동일 확인): 두 실험 모두 자동 검사 90/90 PASS로 같았지만, Human QA 승인은 ±15° **4장** → ±30° **2장**으로 줄었습니다.
서 있어야 하는 소화기·표지판이 넘어지는 각도로 보이고, 축 정렬 BBox에 배경이 더 많이 섞였습니다(평균 넓이 +8%). → ±15° 선택.

![Rotation 15 vs 30](docs/images/10_cutpaste_rotation_15_vs_30.jpg)

## 배운 점
- **Split을 먼저 고정하고 Train에만 보강**해야 평가가 공정하다. 보강 이미지마다 원본 hash를 기록해 Leakage를 자동 검사했다.
- **Loss 숫자만으로 생성 품질을 판단할 수 없다.** VAE는 loss가 계속 내려가도 샘플은 흐릿했고, GAN loss는 붕괴 여부만 알려줬다.
- **WGAN-GP는 DCGAN보다 짧은 학습에서 안정적**이었다 (Mode Collapse · Discriminator 압도 현상 없음).
- **Diffusion은 Prompt를 지키지 않는다.** 객체 수·배경 조건 위반과 Real 데이터와의 Domain Gap(회색 배경, 512px 제품 사진 스타일)을 사람이 확인해야 한다.
- **같은 Seed + 같은 Prompt = 같은 이미지.** 재현성은 장점이지만 합성 데이터셋에 중복이 생기므로 해시 기반 중복 검사가 필요하다.
- **Cut-Paste는 Label 비용을 없애지만, 장면 맥락은 보장하지 않는다.** 자동 Label 검사는 형식·좌표 범위만 확인하므로, 배경 선택(작업 현장)·배치 영역(바닥)·클래스별 회전 범위처럼 "현실적인 장면" 조건을 생성 단계에 넣고 Human QA로 확인해야 한다.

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
03_cutpaste_detection/data/assets/             ← classes.txt + main/ · challenge/ (backgrounds, objects/<class>/)
```

단계별 실행 명령은 각 폴더의 README에 있습니다: [01](01_augmentation_vae/README.md) → [02](02_gan_diffusion/README.md) → [03](03_cutpaste_detection/README.md)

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
├── 03_cutpaste_detection/
│   ├── scripts/          00_check_assets ~ 06_make_qa_report
│   ├── src/common.py
│   ├── reports/          생성 metadata, YOLO label 검사, Human QA CSV, rotation 실험 기록
│   └── EXPERIMENT_NOTES.md
├── docs/images/          README용 대표 결과 이미지
└── requirements.txt
```
