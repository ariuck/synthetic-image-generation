# Banana 1 — GAN · Diffusion 일반화 실험

## 1. 데이터
- Banana Train 수: 417
- 사용한 데이터: `01_augmentation_vae`에서 고정한 Banana Train split 재사용

## 2. DCGAN
- Epoch: 5
- 생성 특징: 바나나 색·형태 없이 알록달록한 격자 노이즈
- 다양성: 16장이 모두 같은 패턴
- 대표 실패: 학습 붕괴 — 마지막 D loss 0.009 / G loss 8.19로 Discriminator가 Generator를 압도

## 3. WGAN-GP
- Epoch: 5
- 생성 특징: 가로로 길쭉한 어두운 황갈색 얼룩 (마지막 C loss -103.5 / G loss -25.3)
- DCGAN과 달랐던 점: 대략적인 길쭉한 형태와 색이 나타나고 샘플마다 크기·위치가 다름
- 대표 실패: 휘어진 모양·꼭지는 아직 없음, 배경 노이즈 남음

## 4. GAN 비교
- 현재 5 Epoch에서 더 안정적으로 보인 방법: WGAN-GP
- 판단 이유: DCGAN은 학습이 무너져 노이즈만 생성, WGAN-GP는 색·형태 특징을 학습하기 시작

## 5. Diffusion
- Model: stabilityai/sd-turbo
- 비교한 Seed: 300 / 301 / 302 / 303
- 선택한 기준 Seed: 300
- 선택 이유: 네 장 모두 "single banana" 조건을 완전히 만족하지 못했지만(300 두 개 겹침, 301·303 여러 개, 302 과도한 클로즈업) 300이 가장 중앙에 정리됨
- Prompt 변경 결과: neutral / dim / strong 모두 구도 동일, 그림자·하이라이트만 약간 변화
- 대표 Artifact: 바나나가 2개로 겹쳐 생성, 배경이 흰색이 아니라 회색 질감

## 6. Domain Gap / QA
- DCGAN과 Real의 가장 큰 차이: Banana 형태 자체가 없음
- WGAN-GP와 Real의 가장 큰 차이: 휘어진 형태·꼭지·반점 같은 디테일 없음
- Diffusion과 Real의 가장 큰 차이: Real은 흰 배경의 바나나 1개(100x100), Diffusion은 회색 질감 배경·여러 개·512x512 제품 사진 스타일
- Automatic QA Total / Pass / Fail: 39 / 37 / 2 (Fail 2건은 같은 Prompt+Seed 300 중복 이미지)
- Human QA에서 발견한 문제: Prompt의 개수·배경 조건 위반

## 7. 학습데이터 사용 판단
- DCGAN: rejected — Banana 특징이 전혀 없음
- WGAN-GP: rejected — 5 Epoch로는 실제 Banana로 보기 어려움
- Diffusion: 일부 사용 — 품질은 높지만 개수·배경 조건 위반 샘플은 제외하고 흰 배경 보정 필요

## 8. 최종 결론
- 이번 Banana 실험에서 가장 적합해 보인 생성 방법: Diffusion (단, Human QA로 걸러서 사용)
- 그대로 사용하기 어려운 방법과 이유: DCGAN·WGAN-GP — 5 Epoch에서는 형태가 나오지 않음
- 품질이 부족하다면 다음에 시도할 개선: GAN은 Epoch 증가, Diffusion은 Negative Prompt("multiple bananas, gray background")·Seed 추가 탐색·배경 제거 후처리
