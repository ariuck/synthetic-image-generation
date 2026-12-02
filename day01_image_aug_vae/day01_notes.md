# 교과 11 · 1일차 실습 결과 — Augmentation + VAE

## 본 실습 (Apple Red 1)
- Split (Seed 42): Train 419 / Val 73 / Test 164 (Test는 제공된 Test 폴더)
- Augmentation: brightness · rotation(±10°) · blur · noise → Train 419장에서 **838장** 생성
- Automatic QA: **838 / 838 PASS**, Human QA용 샘플 16장 (`results/apple/augmentation/human_qa_grid.jpg`)
- Leakage 검사: train/val/test 중복 0, 보강 원본 오류 0 → **PASS**
- VAE (latent 32) Epoch 비교 — Validation 기준

| Epoch | val_loss | val_recon | 관찰 |
|---|---|---|---|
| 1 | 0.0882 | 0.0874 | 복원 이미지가 사과 모양 없는 붉은 덩어리 |
| 5 | 0.0176 | 0.0163 | |
| 10 | 0.0085 | 0.0070 | |
| 100 | 0.0027 | 0.0016 | 복원은 원본과 비슷하지만 표면 디테일이 뭉개짐 |

- Random Sample: Epoch 10은 흐릿한 얼룩, Epoch 100은 사과 형태가 보이지만 일부는 깨진 질감
- Test 평가(Epoch 10 모델, `--eval-only`): `reconstruction_test_latent32_e10.png`

## Mini Challenge (Banana 1)
- Split: Train 417 / Val 73 / Test 166
- Augmentation rotation 10° / 15° 비교 → 15°는 Banana 끝이 프레임 밖으로 잘려 **10° 선택**, 최종 834장은 10°로 재생성
- Automatic QA **834 / 834 PASS**, Leakage **PASS**
- VAE latent 비교 (Epoch 10, Val): **latent 32 = 0.0123**, latent 16 = 0.0299 → **latent 32 선택**, Test는 선택 후 1번만 평가
- Random Sample(latent 32, e10)은 아직 노란 얼룩 수준 — Banana 형태가 나오려면 더 긴 학습 필요

## 관찰한 주의점
- brightness 보강에서 흰 배경까지 회색으로 바뀜 → 배경색 변화가 모델에 편향을 줄 수 있음
- Loss가 낮아져도 VAE 샘플은 흐릿함 → Loss 숫자만으로 생성 품질을 판단하면 안 됨
