"""
데이터 가공 유틸리티
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import pandas as pd
from collections import defaultdict

from .models import Patient, MedicalRecord, Prescription, LabResult


class DataProcessor:
    """환자 데이터 가공 및 분석 유틸리티"""

    @staticmethod
    def patients_to_dataframe(patients: List[Patient]) -> pd.DataFrame:
        """
        환자 목록을 Pandas DataFrame으로 변환

        Args:
            patients: 환자 객체 리스트

        Returns:
            DataFrame
        """
        data = [p.to_dict() for p in patients]
        df = pd.DataFrame(data)

        # 나이 컬럼 추가
        if not df.empty and 'birth_date' in df.columns:
            df['age'] = df['birth_date'].apply(
                lambda x: DataProcessor._calculate_age(x) if pd.notna(x) else None
            )

        return df

    @staticmethod
    def medical_records_to_dataframe(records: List[MedicalRecord]) -> pd.DataFrame:
        """
        진료 기록을 Pandas DataFrame으로 변환

        Args:
            records: 진료 기록 객체 리스트

        Returns:
            DataFrame
        """
        data = [r.to_dict() for r in records]
        df = pd.DataFrame(data)

        # 날짜 컬럼을 datetime으로 변환
        if not df.empty and 'visit_date' in df.columns:
            df['visit_date'] = pd.to_datetime(df['visit_date'])

        return df

    @staticmethod
    def prescriptions_to_dataframe(prescriptions: List[Prescription]) -> pd.DataFrame:
        """
        처방 기록을 Pandas DataFrame으로 변환

        Args:
            prescriptions: 처방 객체 리스트

        Returns:
            DataFrame
        """
        data = [p.to_dict() for p in prescriptions]
        df = pd.DataFrame(data)

        # 날짜 컬럼을 datetime으로 변환
        if not df.empty and 'prescription_date' in df.columns:
            df['prescription_date'] = pd.to_datetime(df['prescription_date'])

        return df

    @staticmethod
    def lab_results_to_dataframe(lab_results: List[LabResult]) -> pd.DataFrame:
        """
        검사 결과를 Pandas DataFrame으로 변환

        Args:
            lab_results: 검사 결과 객체 리스트

        Returns:
            DataFrame
        """
        data = [lr.to_dict() for lr in lab_results]
        df = pd.DataFrame(data)

        # 날짜 컬럼을 datetime으로 변환
        if not df.empty and 'test_date' in df.columns:
            df['test_date'] = pd.to_datetime(df['test_date'])

        # 비정상 여부 컬럼 추가
        if not df.empty and 'abnormal_flag' in df.columns:
            df['is_abnormal'] = df['abnormal_flag'].apply(
                lambda x: x is not None and str(x).upper() in ["H", "L", "A", "ABNORMAL"]
                if pd.notna(x) else False
            )

        return df

    @staticmethod
    def _calculate_age(birth_date_str: str) -> Optional[int]:
        """생년월일로부터 나이 계산"""
        try:
            birth = datetime.strptime(birth_date_str, "%Y-%m-%d")
            today = datetime.now()
            age = today.year - birth.year
            if (today.month, today.day) < (birth.month, birth.day):
                age -= 1
            return age
        except:
            return None

    @staticmethod
    def filter_by_date_range(
        df: pd.DataFrame,
        date_column: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        날짜 범위로 데이터 필터링

        Args:
            df: DataFrame
            date_column: 날짜 컬럼명
            start_date: 시작 날짜 (YYYY-MM-DD)
            end_date: 종료 날짜 (YYYY-MM-DD)

        Returns:
            필터링된 DataFrame
        """
        result_df = df.copy()

        if date_column not in result_df.columns:
            return result_df

        # 날짜 컬럼을 datetime으로 변환
        result_df[date_column] = pd.to_datetime(result_df[date_column])

        if start_date:
            start = pd.to_datetime(start_date)
            result_df = result_df[result_df[date_column] >= start]

        if end_date:
            end = pd.to_datetime(end_date)
            result_df = result_df[result_df[date_column] <= end]

        return result_df

    @staticmethod
    def aggregate_by_department(records_df: pd.DataFrame) -> pd.DataFrame:
        """
        진료과별 통계

        Args:
            records_df: 진료 기록 DataFrame

        Returns:
            진료과별 집계 DataFrame
        """
        if records_df.empty or 'department' not in records_df.columns:
            return pd.DataFrame()

        return records_df.groupby('department').agg({
            'record_id': 'count',
            'patient_id': 'nunique'
        }).rename(columns={
            'record_id': 'visit_count',
            'patient_id': 'unique_patients'
        }).reset_index()

    @staticmethod
    def aggregate_by_diagnosis(records_df: pd.DataFrame) -> pd.DataFrame:
        """
        진단명별 통계

        Args:
            records_df: 진료 기록 DataFrame

        Returns:
            진단명별 집계 DataFrame
        """
        if records_df.empty or 'diagnosis' not in records_df.columns:
            return pd.DataFrame()

        return records_df.groupby('diagnosis').agg({
            'record_id': 'count',
            'patient_id': 'nunique'
        }).rename(columns={
            'record_id': 'diagnosis_count',
            'patient_id': 'unique_patients'
        }).reset_index().sort_values('diagnosis_count', ascending=False)

    @staticmethod
    def get_frequent_medications(prescriptions_df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
        """
        가장 많이 처방된 약물 목록

        Args:
            prescriptions_df: 처방 DataFrame
            top_n: 상위 N개

        Returns:
            약물별 처방 횟수 DataFrame
        """
        if prescriptions_df.empty or 'medications' not in prescriptions_df.columns:
            return pd.DataFrame()

        medication_counts = defaultdict(int)

        for medications in prescriptions_df['medications']:
            if isinstance(medications, list):
                for med in medications:
                    if isinstance(med, dict) and 'name' in med:
                        medication_counts[med['name']] += 1

        result = pd.DataFrame(
            list(medication_counts.items()),
            columns=['medication_name', 'prescription_count']
        ).sort_values('prescription_count', ascending=False).head(top_n)

        return result

    @staticmethod
    def get_abnormal_lab_results(lab_results_df: pd.DataFrame) -> pd.DataFrame:
        """
        비정상 검사 결과만 필터링

        Args:
            lab_results_df: 검사 결과 DataFrame

        Returns:
            비정상 검사 결과 DataFrame
        """
        if lab_results_df.empty:
            return pd.DataFrame()

        if 'is_abnormal' in lab_results_df.columns:
            return lab_results_df[lab_results_df['is_abnormal'] == True]
        elif 'abnormal_flag' in lab_results_df.columns:
            return lab_results_df[
                lab_results_df['abnormal_flag'].apply(
                    lambda x: str(x).upper() in ["H", "L", "A", "ABNORMAL"]
                    if pd.notna(x) else False
                )
            ]

        return pd.DataFrame()

    @staticmethod
    def calculate_visit_frequency(records_df: pd.DataFrame, patient_id: str) -> Dict[str, Any]:
        """
        특정 환자의 방문 빈도 계산

        Args:
            records_df: 진료 기록 DataFrame
            patient_id: 환자 ID

        Returns:
            방문 통계 정보
        """
        patient_records = records_df[records_df['patient_id'] == patient_id]

        if patient_records.empty or 'visit_date' not in patient_records.columns:
            return {
                'total_visits': 0,
                'first_visit': None,
                'last_visit': None,
                'avg_interval_days': None
            }

        patient_records = patient_records.sort_values('visit_date')
        visit_dates = pd.to_datetime(patient_records['visit_date'])

        result = {
            'total_visits': len(patient_records),
            'first_visit': visit_dates.min().strftime('%Y-%m-%d'),
            'last_visit': visit_dates.max().strftime('%Y-%m-%d'),
            'avg_interval_days': None
        }

        if len(visit_dates) > 1:
            intervals = visit_dates.diff().dropna()
            result['avg_interval_days'] = intervals.mean().days

        return result

    @staticmethod
    def merge_patient_data(
        patient: Patient,
        medical_records: List[MedicalRecord],
        prescriptions: List[Prescription],
        lab_results: Optional[List[LabResult]] = None
    ) -> Dict[str, Any]:
        """
        환자의 모든 데이터를 하나로 통합

        Args:
            patient: 환자 정보
            medical_records: 진료 기록 목록
            prescriptions: 처방 목록
            lab_results: 검사 결과 목록 (선택)

        Returns:
            통합된 환자 데이터
        """
        result = {
            'patient': patient.to_dict(),
            'summary': {
                'total_visits': len(medical_records),
                'total_prescriptions': len(prescriptions),
                'total_lab_results': len(lab_results) if lab_results else 0,
                'age': patient.get_age()
            },
            'medical_records': [r.to_dict() for r in medical_records],
            'prescriptions': [p.to_dict() for p in prescriptions],
        }

        if lab_results:
            result['lab_results'] = [lr.to_dict() for lr in lab_results]
            # 비정상 검사 결과 수 추가
            abnormal_count = sum(1 for lr in lab_results if lr.is_abnormal())
            result['summary']['abnormal_lab_results'] = abnormal_count

        return result

    @staticmethod
    def export_to_csv(df: pd.DataFrame, file_path: str) -> bool:
        """
        DataFrame을 CSV 파일로 저장

        Args:
            df: DataFrame
            file_path: 파일 경로

        Returns:
            성공 여부
        """
        try:
            df.to_csv(file_path, index=False, encoding='utf-8-sig')
            return True
        except Exception as e:
            print(f"CSV 저장 중 오류: {str(e)}")
            return False

    @staticmethod
    def export_to_excel(df: pd.DataFrame, file_path: str, sheet_name: str = 'Sheet1') -> bool:
        """
        DataFrame을 Excel 파일로 저장

        Args:
            df: DataFrame
            file_path: 파일 경로
            sheet_name: 시트명

        Returns:
            성공 여부
        """
        try:
            df.to_excel(file_path, sheet_name=sheet_name, index=False, engine='openpyxl')
            return True
        except Exception as e:
            print(f"Excel 저장 중 오류: {str(e)}")
            return False
