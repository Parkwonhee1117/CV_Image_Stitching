# 🧵 이미지 스티칭 (Image Stitching)

## 📌 프로젝트 설명

본 프로젝트는 OpenCV를 활용하여 여러 장의 이미지를 하나의 파노라마 이미지로 자동 정합(stitching)하는 프로그램입니다.
특징점 추출부터 매칭, 변환 행렬 계산, 이미지 워핑 및 블렌딩까지의 전체 과정을 직접 구현하였습니다.

---

## 🎯 주요 기능

* SIFT 기반 특징점 추출
* KNN 매칭 및 Lowe's Ratio Test 적용
* RANSAC 기반 Homography 계산
* Perspective Warping (투영 변환)
* Translation 보정을 통한 이미지 잘림 방지
* Alpha Blending을 통한 자연스러운 이미지 연결
* 3장의 이미지를 이용한 파노라마 생성

---

## 🧠 구현 방법

### 1. 특징점 추출 (Feature Detection)

* SIFT 알고리즘을 사용하여 이미지에서 특징점과 디스크립터를 추출

### 2. 특징점 매칭 (Feature Matching)

* Brute-Force Matcher와 KNN 방식(k=2)을 사용
* Lowe's Ratio Test를 통해 신뢰도 높은 매칭만 선택

### 3. Homography 계산

* RANSAC 알고리즘을 사용하여 이상치를 제거하고 변환 행렬 계산

### 4. 이미지 워핑 (Image Warping)

* `cv2.warpPerspective`를 사용하여 이미지를 변환
* Translation 행렬을 추가하여 이미지 잘림 방지

### 5. 이미지 블렌딩 (Image Blending)

* 겹치는 영역에 대해 Alpha Blending 적용 (0.5 : 0.5)
* 자연스러운 경계 생성

---

## 📂 입력 이미지

<img width="3024" height="4032" alt="Image_1" src="https://github.com/user-attachments/assets/f2b4e310-fafb-4180-911f-6534382f365d" />
<img width="3024" height="4032" alt="Image_2" src="https://github.com/user-attachments/assets/7a3646b2-566e-4a41-a7ec-d86cc58e2342" />
<img width="3024" height="4032" alt="Image_3" src="https://github.com/user-attachments/assets/19f7b04a-861b-4de4-8585-da9abef3f183" />

※ 이미지 간에는 반드시 일정 수준 이상의 겹치는 영역이 필요합니다.

---

## 🚀 실행 방법

```bash
python image_stitching.py
```

---

## 🖼️ 결과 이미지

아래는 스티칭 결과입니다.

<img width="2215" height="1515" alt="final_Image" src="https://github.com/user-attachments/assets/aaa78298-eb32-4149-9817-6c5452e611ef" />

---

## ⚠️ 주의 사항

* 모든 이미지는 동일한 방향(회전 없이)으로 맞춰야 합니다.
* 이미지 간 겹치는 영역이 부족하면 스티칭이 실패할 수 있습니다.
* 평면(Planar) 환경에서 가장 좋은 결과를 얻을 수 있습니다.

---

## 💡 추가 구현 기능

* Alpha Blending을 통한 경계 부드럽게 처리
* Translation 보정을 통한 캔버스 자동 확장

---

## 🔧 향후 개선 방향

* Cylindrical / Spherical Projection 적용
* Multi-band blending을 통한 고급 이미지 합성
* 자동 이미지 정렬 기능 추가
* 딥러닝 기반 매칭 기법 적용

---

## 🛠️ 개발 환경

* Python 3.x
* OpenCV (opencv-contrib-python)
* NumPy

---

## 📢 참고 사항

본 프로젝트는 OpenCV의 고수준 API(`cv2.Stitcher`)를 사용하지 않고,
이미지 스티칭의 전 과정을 직접 구현하였습니다.
