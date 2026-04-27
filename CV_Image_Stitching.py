import cv2
import numpy as np

def stitch_pair(img_base, img_target):
    """
    img_target을 img_base의 좌표계로 변환하여 합성합니다.
    이동 변환(Translation)을 통해 이미지가 잘리는 현상을 방지합니다.
    """
    # 1. 특징점 추출 (SIFT)
    sift = cv2.SIFT_create()
    kp_base, desc_base = sift.detectAndCompute(img_base, None)
    kp_target, desc_target = sift.detectAndCompute(img_target, None)

    # 2. 특징점 매칭 (KNN Matcher)
    matcher = cv2.BFMatcher()
    raw_matches = matcher.knnMatch(desc_target, desc_base, k=2)
    
    # Lowe's ratio test (안정적인 매칭점 선별)
    good = [m for m, n in raw_matches if m.distance < 0.7 * n.distance]

    if len(good) < 10:
        print("❌ 매칭점이 부족하여 합성을 중단합니다.")
        return img_base

    # 3. 호모그래피(Homography) 계산
    src_pts = np.float32([kp_target[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst_pts = np.float32([kp_base[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    H, _ = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)

    # 4. 캔버스 크기 및 좌표 이동 보정 (중요!)
    h_b, w_b = img_base.shape[:2]
    h_t, w_t = img_target.shape[:2]
    
    # target 이미지의 모서리가 변환될 위치 계산
    pts_target = np.float32([[0, 0], [0, h_t], [w_t, h_t], [w_t, 0]]).reshape(-1, 1, 2)
    pts_target_transformed = cv2.perspectiveTransform(pts_target, H)
    
    # 전체 캔버스 영역 계산
    pts_base = np.float32([[0, 0], [0, h_b], [w_b, h_b], [w_b, 0]]).reshape(-1, 1, 2)
    all_pts = np.concatenate((pts_base, pts_target_transformed), axis=0)
    
    [x_min, y_min] = np.int32(all_pts.min(axis=0).ravel() - 0.5)
    [x_max, y_max] = np.int32(all_pts.max(axis=0).ravel() + 0.5)

    # 음수 좌표를 양수로 변환하는 이동 행렬
    t_dist = [-x_min, -y_min]
    H_translation = np.array([[1, 0, t_dist[0]], [0, 1, t_dist[1]], [0, 0, 1]])

    # 5. 이미지 워핑 및 배치
    # Target 이미지 워핑
    output_img = cv2.warpPerspective(img_target, H_translation.dot(H), (x_max - x_min, y_max - y_min))
    
    # Base 이미지 배치 공간 확보
    base_warped = np.zeros_like(output_img)
    base_warped[t_dist[1]:h_b + t_dist[1], t_dist[0]:w_b + t_dist[0]] = img_base
    
    # 6. Alpha Blending (겹치는 영역 부드럽게 합성)
    mask_base = (cv2.cvtColor(base_warped, cv2.COLOR_BGR2GRAY) > 0)
    mask_target = (cv2.cvtColor(output_img, cv2.COLOR_BGR2GRAY) > 0)
    
    overlap = mask_base & mask_target
    
    # 겹치는 부분은 5:5 블렌딩, 나머지는 각각 유지
    output_img[overlap] = cv2.addWeighted(base_warped, 0.5, output_img, 0.5, 0)[overlap]
    output_img[mask_base & ~overlap] = base_warped[mask_base & ~overlap]

    return output_img

if __name__ == "__main__":
    # 1. 이미지 로드 (파일 경로 확인 필수)
    paths = ["Image_1.jpg", "Image_2.jpg", "Image_3.jpg"]
    imgs = []

    print("📂 이미지 로딩 및 전처리 중...")
    for p in paths:
        img = cv2.imread(p)
        if img is not None:
            # 연산 속도와 왜곡 방지를 위해 적절한 해상도로 조절 (가로 640px)
            h, w = img.shape[:2]
            img = cv2.resize(img, (640, int(h * (640 / w))))
            imgs.append(img)
        else:
            print(f"❌ {p}를 찾을 수 없습니다.")

    if len(imgs) < 3:
        print("💡 최소 3장의 이미지가 필요합니다.")
        exit()

    print("🚀 파노라마 스티칭 시작...")
    
    # 2. 중앙 이미지(Image 2)를 기준으로 스티칭 진행
    # Step A: Image 2에 Image 1(왼쪽)을 붙임
    print("🔄 1단계: Image 2 + Image 1 합성 중...")
    result = stitch_pair(imgs[1], imgs[0])
    
    # Step B: 결과물에 Image 3(오른쪽)을 붙임
    print("🔄 2단계: 결과물 + Image 3 합성 중...")
    result = stitch_pair(result, imgs[2])

    # 3. 결과 저장 및 확인
    cv2.imwrite("final_Image.jpg", result)
    print("✅ 모든 작업 완료! 'final_panorama.jpg'로 저장되었습니다.")
    
    # 창 크기 조절 가능하도록 설정
    cv2.namedWindow("Final Result", cv2.WINDOW_NORMAL)
    cv2.imshow("Final Result", result)
    cv2.waitKey(0)
    cv2.destroyAllWindows()