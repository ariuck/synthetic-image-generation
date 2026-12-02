# Day01 Mini Challenge - Banana 1

## 1. 데이터
- Source Training: 490장 (`Banana 1` Training)
- Source Test: 166장 (`Banana 1` Test)
- Train: 417
- Validation: 73
- Test: 166

## 2. Augmentation
- 비교한 Rotation: 10° / 15°
- 선택한 Rotation: **10°**
- 선택 이유: Banana가 100x100 이미지를 거의 꽉 채워서 15°에서는 끝부분이 프레임 밖으로 잘림 (`augmentation_grid_rot15_0.jpg`)
- 생성된 Augmented Image 수: 834 (Train 417 × 2)
- Metadata 확인 결과: file / method / source / source_hash / parameter / seed / approved 기록, approved=pending

## 3. VAE
- 고정 Epoch: 10
- 비교한 Latent: 32 / 16
- Latent 32 Validation 결과: val_loss 0.0123 (recon 0.0107)
- Latent 16 Validation 결과: val_loss 0.0299 (recon 0.0291)
- 선택한 Latent: **32**
- 선택 이유: Validation loss가 절반 이하
- Final Test Reconstruction 결과: 휘어진 Banana 윤곽과 노란색은 복원되지만 꼭지·반점 디테일은 뭉개짐

## 4. QA
- Automatic QA: 834 / 834 PASS
- Human QA: `results/banana/augmentation/human_qa_grid.jpg` 16장 (직접 확인 후 판정)
- 학습용으로 사용하기 어려운 이미지가 있었는가?: brightness 보강에서 흰 배경이 회색으로 바뀜
- 이유: 실제 데이터는 흰 배경뿐이라 배경색 변화가 불필요한 편향이 될 수 있음

## 5. Leakage
- Leakage Check: PASS (train/val/test 중복 0, 보강 원본 오류 0)
- Test를 Train에 섞지 않은 이유: 처음 보는 데이터에서의 성능을 공정하게 측정하기 위해

## 6. Apple과 Banana 비교
- Augmentation에서 공통으로 적용할 수 있었던 점: brightness / blur / noise 방식과 Metadata·QA·Leakage 절차
- Banana에서 다시 판단해야 했던 점: 길쭉한 형태라 회전 시 프레임 밖으로 잘리는 문제
- Apple VAE 결과와 Banana VAE 결과의 차이: 같은 Epoch 10에서 Banana val_loss 0.0123 > Apple 0.0085, Random Sample도 Banana가 더 흐릿함

## 7. 오늘의 결론
- Augmentation과 VAE의 가장 큰 차이: Augmentation은 기존 이미지를 직접 변형, VAE는 특징을 학습해 새 이미지를 생성
- Validation을 사용한 이유: Test를 보지 않고 Epoch·Latent 같은 조건을 고르기 위해
- 오늘 가장 중요하다고 생각한 데이터 관리 원칙: Split을 먼저 고정하고 Train에만 보강하며, Leakage를 검사한다
