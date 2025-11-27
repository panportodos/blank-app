"""
한차트클라우드 화면 캡처 - 간단 버전

사용법:
1. 한차트클라우드 환자 목록 화면을 엽니다
2. 이 스크립트를 실행합니다
3. 안내에 따라 영역을 선택합니다
4. 자동으로 스크롤하며 데이터를 수집합니다
"""

import pyautogui
import time
import pandas as pd
from datetime import datetime
from PIL import Image
import os

try:
    import easyocr
    reader = easyocr.Reader(['ko', 'en'])
    USE_EASYOCR = True
    print("✓ EasyOCR 사용")
except ImportError:
    try:
        import pytesseract
        USE_EASYOCR = False
        print("✓ Pytesseract 사용")
    except ImportError:
        print("❌ OCR 라이브러리가 설치되지 않았습니다.")
        print("다음 명령어로 설치하세요:")
        print("  pip install easyocr")
        print("  또는")
        print("  pip install pytesseract")
        exit(1)


def capture_region(x, y, width, height):
    """지정된 영역 캡처"""
    return pyautogui.screenshot(region=(x, y, width, height))


def extract_text(image):
    """이미지에서 텍스트 추출"""
    import numpy as np

    if USE_EASYOCR:
        img_array = np.array(image)
        results = reader.readtext(img_array)
        return [text for (bbox, text, conf) in results if conf > 0.3]
    else:
        import cv2
        img_array = np.array(image)
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        text = pytesseract.image_to_string(gray, lang='kor+eng')
        return [line.strip() for line in text.split('\n') if line.strip()]


def main():
    print("=" * 70)
    print("한차트클라우드 환자 목록 자동 추출 도구 (간단 버전)")
    print("=" * 70)

    # 1. 영역 선택
    print("\n[1단계] 환자 목록 영역 선택")
    print("- 한차트클라우드 환자 목록 화면을 열어두세요")
    input("- 준비되면 Enter를 누르세요...")

    print("\n잠시 후 마우스를 환자 목록 테이블의 왼쪽 위로 이동하세요")
    for i in range(3, 0, -1):
        print(f"  {i}초...")
        time.sleep(1)

    x1, y1 = pyautogui.position()
    print(f"✓ 시작점: ({x1}, {y1})")

    print("\n이제 마우스를 환자 목록 테이블의 오른쪽 아래로 이동하세요")
    for i in range(3, 0, -1):
        print(f"  {i}초...")
        time.sleep(1)

    x2, y2 = pyautogui.position()
    print(f"✓ 끝점: ({x2}, {y2})")

    region = (x1, y1, x2 - x1, y2 - y1)
    print(f"\n선택 영역: 위치({region[0]}, {region[1]}) 크기({region[2]}x{region[3]})")

    # 2. 설정
    print("\n[2단계] 수집 설정")
    max_scrolls = input("스크롤 횟수 (기본 30회): ").strip()
    max_scrolls = int(max_scrolls) if max_scrolls else 30

    # 3. 자동 수집 시작
    print("\n[3단계] 자동 수집 시작")
    print(f"- {max_scrolls}회 스크롤하며 데이터를 수집합니다")
    print("- Ctrl+C로 중단할 수 있습니다")
    print("\n5초 후 시작합니다. 한차트클라우드 창을 활성화하세요!")

    for i in range(5, 0, -1):
        print(f"  {i}초...")
        time.sleep(1)

    # 캡처 디렉토리 생성
    output_dir = "patient_captures"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 마우스를 영역 중앙으로 이동
    pyautogui.moveTo(region[0] + region[2]//2, region[1] + region[3]//2)

    all_texts = []
    seen_texts = set()

    try:
        for i in range(max_scrolls):
            print(f"\n[{i+1}/{max_scrolls}] 캡처 중...", end=" ")

            # 캡처
            screenshot = capture_region(*region)

            # 텍스트 추출
            texts = extract_text(screenshot)

            # 새로운 텍스트만 추가
            new_count = 0
            for text in texts:
                if text not in seen_texts and len(text) > 2:  # 최소 길이 필터
                    all_texts.append({
                        'text': text,
                        'capture_number': i + 1,
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
                    seen_texts.add(text)
                    new_count += 1

            print(f"✓ {new_count}개 새 항목")

            # 이미지 저장 (선택사항)
            # screenshot.save(f"{output_dir}/capture_{i+1:03d}.png")

            # 스크롤
            if i < max_scrolls - 1:
                pyautogui.scroll(-300)  # 아래로 스크롤
                time.sleep(0.8)

    except KeyboardInterrupt:
        print("\n\n중단되었습니다.")

    # 4. 결과 저장
    print("\n" + "=" * 70)
    print(f"수집 완료! 총 {len(all_texts)}개 항목")

    if all_texts:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        # CSV 저장
        df = pd.DataFrame(all_texts)
        csv_file = f"환자목록_{timestamp}.csv"
        df.to_csv(csv_file, index=False, encoding='utf-8-sig')
        print(f"\n✓ CSV 저장: {csv_file}")

        # Excel 저장
        excel_file = f"환자목록_{timestamp}.xlsx"
        df.to_excel(excel_file, index=False, engine='openpyxl')
        print(f"✓ Excel 저장: {excel_file}")

        # 미리보기
        print("\n[데이터 미리보기]")
        print(df.head(20).to_string())

        print(f"\n총 {len(df)}행이 저장되었습니다.")
    else:
        print("\n수집된 데이터가 없습니다.")

    print("\n완료!")


if __name__ == "__main__":
    main()
