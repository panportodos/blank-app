"""
한차트클라우드 데이터 분석 예제
"""

from onechart_cloud import OneChartCloudClient, DataProcessor
from onechart_cloud.models import Patient, MedicalRecord, Prescription, LabResult

# 클라이언트 초기화
client = OneChartCloudClient(
    api_url="https://api.onechart-cloud.com",
    api_key="your-api-key",
    api_secret="your-api-secret"
)

# 인증
client.authenticate()

# 1. 환자 목록 조회 및 분석
print("=== 환자 데이터 분석 ===")
patients_data = client.get_patients(limit=100)
patients = [Patient.from_dict(p) for p in patients_data]

# DataFrame으로 변환
patients_df = DataProcessor.patients_to_dataframe(patients)

# 성별 통계
print("\n성별 통계:")
print(patients_df['gender'].value_counts())

# 연령대 분포
print("\n연령대 분포:")
patients_df['age_group'] = patients_df['age'].apply(
    lambda x: f"{(x//10)*10}대" if x is not None else "미상"
)
print(patients_df['age_group'].value_counts().sort_index())

# 2. 진료 기록 분석
print("\n\n=== 진료 기록 분석 ===")
all_records = []
for patient in patients[:10]:  # 샘플로 처음 10명만
    records_data = client.get_medical_records(patient.patient_id)
    if records_data:
        all_records.extend([MedicalRecord.from_dict(r) for r in records_data])

if all_records:
    records_df = DataProcessor.medical_records_to_dataframe(all_records)

    # 진료과별 통계
    dept_stats = DataProcessor.aggregate_by_department(records_df)
    print("\n진료과별 통계:")
    print(dept_stats)

    # 진단명별 통계
    diagnosis_stats = DataProcessor.aggregate_by_diagnosis(records_df)
    print("\n주요 진단명 Top 5:")
    print(diagnosis_stats.head())

    # 날짜 범위 필터링
    filtered_df = DataProcessor.filter_by_date_range(
        records_df,
        date_column='visit_date',
        start_date='2024-01-01',
        end_date='2024-12-31'
    )
    print(f"\n2024년 진료 건수: {len(filtered_df)}")

# 3. 처방 분석
print("\n\n=== 처방 분석 ===")
all_prescriptions = []
for patient in patients[:10]:
    prescriptions_data = client.get_prescriptions(patient.patient_id)
    if prescriptions_data:
        all_prescriptions.extend([Prescription.from_dict(p) for p in prescriptions_data])

if all_prescriptions:
    prescriptions_df = DataProcessor.prescriptions_to_dataframe(all_prescriptions)

    # 가장 많이 처방된 약물
    frequent_meds = DataProcessor.get_frequent_medications(prescriptions_df, top_n=10)
    print("\n가장 많이 처방된 약물 Top 10:")
    print(frequent_meds)

# 4. 검사 결과 분석
print("\n\n=== 검사 결과 분석 ===")
all_lab_results = []
for patient in patients[:10]:
    lab_results_data = client.get_lab_results(patient.patient_id)
    if lab_results_data:
        all_lab_results.extend([LabResult.from_dict(lr) for lr in lab_results_data])

if all_lab_results:
    lab_results_df = DataProcessor.lab_results_to_dataframe(all_lab_results)

    # 비정상 검사 결과
    abnormal_df = DataProcessor.get_abnormal_lab_results(lab_results_df)
    print(f"\n전체 검사 결과: {len(lab_results_df)}")
    print(f"비정상 검사 결과: {len(abnormal_df)} ({len(abnormal_df)/len(lab_results_df)*100:.1f}%)")

    if not abnormal_df.empty:
        print("\n비정상 검사 항목 Top 5:")
        print(abnormal_df['test_name'].value_counts().head())

# 5. 특정 환자의 통합 데이터
if patients:
    print("\n\n=== 특정 환자 통합 데이터 ===")
    sample_patient = patients[0]

    # 해당 환자의 모든 데이터 조회
    patient_records_data = client.get_medical_records(sample_patient.patient_id)
    patient_prescriptions_data = client.get_prescriptions(sample_patient.patient_id)
    patient_lab_results_data = client.get_lab_results(sample_patient.patient_id)

    patient_records = [MedicalRecord.from_dict(r) for r in patient_records_data] if patient_records_data else []
    patient_prescriptions = [Prescription.from_dict(p) for p in patient_prescriptions_data] if patient_prescriptions_data else []
    patient_lab_results = [LabResult.from_dict(lr) for lr in patient_lab_results_data] if patient_lab_results_data else []

    # 통합 데이터 생성
    integrated_data = DataProcessor.merge_patient_data(
        sample_patient,
        patient_records,
        patient_prescriptions,
        patient_lab_results
    )

    print(f"\n환자: {sample_patient.name} ({sample_patient.chart_no})")
    print(f"총 방문 횟수: {integrated_data['summary']['total_visits']}")
    print(f"총 처방 수: {integrated_data['summary']['total_prescriptions']}")
    print(f"총 검사 결과 수: {integrated_data['summary']['total_lab_results']}")
    print(f"비정상 검사 결과 수: {integrated_data['summary'].get('abnormal_lab_results', 0)}")

    # 방문 빈도 분석
    if patient_records:
        patient_records_df = DataProcessor.medical_records_to_dataframe(patient_records)
        visit_freq = DataProcessor.calculate_visit_frequency(patient_records_df, sample_patient.patient_id)

        print(f"\n방문 통계:")
        print(f"  첫 방문: {visit_freq['first_visit']}")
        print(f"  마지막 방문: {visit_freq['last_visit']}")
        if visit_freq['avg_interval_days']:
            print(f"  평균 방문 간격: {visit_freq['avg_interval_days']:.1f}일")

# 6. 데이터 내보내기
print("\n\n=== 데이터 내보내기 ===")

# CSV로 저장
if not patients_df.empty:
    if DataProcessor.export_to_csv(patients_df, "patients_export.csv"):
        print("환자 데이터를 CSV로 저장했습니다: patients_export.csv")

# Excel로 저장
if all_records:
    if DataProcessor.export_to_excel(records_df, "medical_records_export.xlsx", sheet_name="진료기록"):
        print("진료 기록을 Excel로 저장했습니다: medical_records_export.xlsx")

print("\n분석 완료!")
