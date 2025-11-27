"""
한차트클라우드 화면 캡처 및 환자 목록 추출 스크립트

화면에 표시된 환자 목록을 OCR로 추출하여 CSV/Excel로 저장합니다.
"""

import pyautogui
import time
import cv2
import numpy as np
from PIL import Image
import pandas as pd
from datetime import datetime
import os
import re
try:
    import easyocr
    USE_EASYOCR = True
except ImportError:
    import pytesseract
    USE_EASYOCR = False


class OneChartScreenCapture:
    """한차트클라우드 화면 캡처 및 데이터 추출"""

    def __init__(self, output_dir="captures"):
        """
        초기화

        Args:
            output_dir: 캡처 이미지 저장 디렉토리
        """
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # OCR 리더 초기화
        if USE_EASYOCR:
            print("EasyOCR 사용")
            self.reader = easyocr.Reader(['ko', 'en'])
        else:
            print("Pytesseract 사용")
            self.reader = None

        self.captured_patients = []
        self.seen_texts = set()  # 중복 제거용

    def select_region(self):
        """
        사용자가 환자 목록 영역을 선택하도록 안내

        Returns:
            (x, y, width, height) 튜플
        """
        print("\n=== 환자 목록 영역 선택 ===")
        print("1. 잠시 후 마우스를 환자 목록 영역의 왼쪽 위 모서리로 이동하세요.")
        print("2. 3초 카운트다운 후 현재 마우스 위치가 시작점으로 설정됩니다.")

        for i in range(3, 0, -1):
            print(f"{i}...")
            time.sleep(1)

        x1, y1 = pyautogui.position()
        print(f"✓ 시작점: ({x1}, {y1})")

        print("\n3. 이제 마우스를 환자 목록 영역의 오른쪽 아래 모서리로 이동하세요.")

        for i in range(3, 0, -1):
            print(f"{i}...")
            time.sleep(1)

        x2, y2 = pyautogui.position()
        print(f"✓ 끝점: ({x2}, {y2})")

        width = x2 - x1
        height = y2 - y1

        print(f"\n선택된 영역: ({x1}, {y1}) - 크기: {width}x{height}")

        return (x1, y1, width, height)

    def capture_screen(self, region=None):
        """
        화면 캡처

        Args:
            region: (x, y, width, height) 튜플. None이면 전체 화면

        Returns:
            PIL Image 객체
        """
        if region:
            screenshot = pyautogui.screenshot(region=region)
        else:
            screenshot = pyautogui.screenshot()

        return screenshot

    def extract_text_easyocr(self, image):
        """
        EasyOCR을 사용한 텍스트 추출

        Args:
            image: PIL Image 객체

        Returns:
            추출된 텍스트 리스트
        """
        # PIL Image를 numpy array로 변환
        img_array = np.array(image)

        # OCR 실행
        results = self.reader.readtext(img_array)

        # 텍스트만 추출
        texts = [text for (bbox, text, conf) in results if conf > 0.3]

        return texts

    def extract_text_pytesseract(self, image):
        """
        Pytesseract를 사용한 텍스트 추출

        Args:
            image: PIL Image 객체

        Returns:
            추출된 텍스트 리스트
        """
        # 이미지 전처리
        img_array = np.array(image)
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

        # 이진화
        _, binary = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)

        # OCR 실행
        text = pytesseract.image_to_string(
            binary,
            lang='kor+eng',
            config='--psm 6'
        )

        # 줄바꿈으로 분리
        texts = [line.strip() for line in text.split('\n') if line.strip()]

        return texts

    def extract_text(self, image):
        """
        이미지에서 텍스트 추출

        Args:
            image: PIL Image 객체

        Returns:
            추출된 텍스트 리스트
        """
        if USE_EASYOCR:
            return self.extract_text_easyocr(image)
        else:
            return self.extract_text_pytesseract(image)

    def parse_patient_data(self, texts):
        """
        추출된 텍스트에서 환자 정보 파싱

        Args:
            texts: 텍스트 리스트

        Returns:
            환자 정보 딕셔너리 리스트
        """
        patients = []

        # 환자 정보 패턴 (예: 이름, 차트번호, 생년월일 등)
        # 실제 한차트클라우드 화면 구조에 맞게 조정 필요

        for text in texts:
            # 텍스트가 이미 처리되었으면 건너뛰기
            if text in self.seen_texts:
                continue

            # 간단한 패턴 매칭 (실제 화면에 맞게 조정 필요)
            # 예: "홍길동 12345 1990-01-01 남"

            # 여기서는 모든 텍스트를 일단 저장
            patient = {
                'raw_text': text,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

            patients.append(patient)
            self.seen_texts.add(text)

        return patients

    def scroll_down(self, clicks=3):
        """
        스크롤 다운

        Args:
            clicks: 스크롤 클릭 수 (음수)
        """
        pyautogui.scroll(-clicks * 100)
        time.sleep(0.5)  # 스크롤 후 대기

    def auto_capture_with_scroll(
        self,
        region,
        max_scrolls=50,
        scroll_amount=3,
        delay=1.0
    ):
        """
        스크롤하면서 자동으로 캡처 및 데이터 추출

        Args:
            region: 캡처 영역 (x, y, width, height)
            max_scrolls: 최대 스크롤 횟수
            scroll_amount: 한 번에 스크롤할 양
            delay: 캡처 간 대기 시간 (초)

        Returns:
            추출된 환자 데이터 리스트
        """
        print(f"\n=== 자동 캡처 시작 ===")
        print(f"최대 {max_scrolls}회 스크롤하며 데이터를 수집합니다.")
        print("Ctrl+C를 눌러 중단할 수 있습니다.\n")

        # 캡처 영역으로 마우스 이동
        pyautogui.moveTo(region[0] + region[2]//2, region[1] + region[3]//2)
        time.sleep(1)

        all_patients = []
        no_new_data_count = 0

        try:
            for i in range(max_scrolls):
                print(f"[{i+1}/{max_scrolls}] 캡처 중...", end=" ")

                # 화면 캡처
                screenshot = self.capture_screen(region)

                # 캡처 이미지 저장 (선택사항)
                filename = os.path.join(
                    self.output_dir,
                    f"capture_{i+1:03d}.png"
                )
                screenshot.save(filename)

                # 텍스트 추출
                texts = self.extract_text(screenshot)

                # 환자 데이터 파싱
                patients = self.parse_patient_data(texts)

                if patients:
                    print(f"✓ {len(patients)}개 항목 발견")
                    all_patients.extend(patients)
                    no_new_data_count = 0
                else:
                    print("새로운 데이터 없음")
                    no_new_data_count += 1

                # 연속으로 5번 새 데이터가 없으면 종료
                if no_new_data_count >= 5:
                    print("\n더 이상 새로운 데이터가 없습니다. 종료합니다.")
                    break

                # 스크롤 다운
                if i < max_scrolls - 1:
                    self.scroll_down(scroll_amount)
                    time.sleep(delay)

        except KeyboardInterrupt:
            print("\n\n사용자가 중단했습니다.")

        print(f"\n총 {len(all_patients)}개의 항목을 수집했습니다.")

        return all_patients

    def save_to_csv(self, data, filename="patients_from_screen.csv"):
        """
        데이터를 CSV로 저장

        Args:
            data: 환자 데이터 리스트
            filename: 저장할 파일명
        """
        if not data:
            print("저장할 데이터가 없습니다.")
            return

        df = pd.DataFrame(data)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"\n✓ CSV 파일 저장 완료: {filename}")

    def save_to_excel(self, data, filename="patients_from_screen.xlsx"):
        """
        데이터를 Excel로 저장

        Args:
            data: 환자 데이터 리스트
            filename: 저장할 파일명
        """
        if not data:
            print("저장할 데이터가 없습니다.")
            return

        df = pd.DataFrame(data)
        df.to_excel(filename, index=False, engine='openpyxl')
        print(f"✓ Excel 파일 저장 완료: {filename}")


def main():
    """메인 실행 함수"""
    print("=" * 60)
    print("한차트클라우드 환자 목록 추출 도구")
    print("=" * 60)

    # 캡처 객체 생성
    capture = OneChartScreenCapture()

    # 사용자가 영역 선택
    print("\n한차트클라우드 환자 목록이 보이는 창을 활성화한 후 진행하세요.")
    input("준비되면 Enter를 누르세요...")

    region = capture.select_region()

    print("\n영역이 올바르게 선택되었나요?")
    confirm = input("계속하려면 'y'를 입력하세요 (y/n): ")

    if confirm.lower() != 'y':
        print("취소되었습니다.")
        return

    # 자동 캡처 및 데이터 수집
    print("\n5초 후 자동 캡처를 시작합니다...")
    print("한차트클라우드 창을 활성화하세요!")

    for i in range(5, 0, -1):
        print(f"{i}...")
        time.sleep(1)

    # 스크롤 설정
    print("\n스크롤 설정:")
    max_scrolls = input("최대 스크롤 횟수 (기본: 50): ").strip()
    max_scrolls = int(max_scrolls) if max_scrolls else 50

    # 자동 캡처 실행
    patients_data = capture.auto_capture_with_scroll(
        region=region,
        max_scrolls=max_scrolls,
        scroll_amount=3,
        delay=1.0
    )

    # 데이터 저장
    if patients_data:
        print("\n데이터를 저장합니다...")

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        csv_filename = f"patients_screen_{timestamp}.csv"
        excel_filename = f"patients_screen_{timestamp}.xlsx"

        capture.save_to_csv(patients_data, csv_filename)
        capture.save_to_excel(patients_data, excel_filename)

        print("\n추출된 데이터 미리보기:")
        df = pd.DataFrame(patients_data)
        print(df.head(10))

        print(f"\n총 {len(patients_data)}개 항목이 추출되었습니다.")
        print(f"캡처 이미지: {capture.output_dir}/ 폴더")
    else:
        print("\n추출된 데이터가 없습니다.")


if __name__ == "__main__":
    main()
