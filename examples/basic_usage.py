"""
한차트클라우드 기본 사용 예제
"""

from onechart_cloud import OneChartCloudClient, Patient, DataProcessor

# 1. 클라이언트 초기화
client = OneChartCloudClient(
    api_url="https://api.onechart-cloud.com",  # 실제 API URL로 변경
    api_key="your-api-key",  # 실제 API 키로 변경
    api_secret="your-api-secret"  # 실제 API 시크릿으로 변경
)

# 2. 인증
if client.authenticate():
    print("인증 성공!")

    # 3. 환자 검색
    patients_data = client.search_patients("홍길동", search_type="name")
    if patients_data:
        print(f"\n검색된 환자 수: {len(patients_data)}")

        # Patient 객체로 변환
        patients = [Patient.from_dict(p) for p in patients_data]

        # 첫 번째 환자 정보 출력
        if patients:
            patient = patients[0]
            print(f"\n환자 정보:")
            print(f"  이름: {patient.name}")
            print(f"  차트번호: {patient.chart_no}")
            print(f"  생년월일: {patient.birth_date}")
            print(f"  나이: {patient.get_age()}세")
            print(f"  성별: {patient.gender}")

            # 4. 환자의 진료 기록 조회
            records_data = client.get_medical_records(
                patient_id=patient.patient_id,
                start_date="2024-01-01",
                end_date="2024-12-31"
            )

            if records_data:
                print(f"\n진료 기록 수: {len(records_data)}")

                # DataFrame으로 변환
                from onechart_cloud.models import MedicalRecord
                records = [MedicalRecord.from_dict(r) for r in records_data]
                df = DataProcessor.medical_records_to_dataframe(records)

                print("\n최근 진료 기록:")
                print(df[['visit_date', 'department', 'diagnosis']].head())

            # 5. 환자의 처방 기록 조회
            prescriptions_data = client.get_prescriptions(
                patient_id=patient.patient_id,
                start_date="2024-01-01"
            )

            if prescriptions_data:
                print(f"\n처방 기록 수: {len(prescriptions_data)}")

            # 6. 환자의 검사 결과 조회
            lab_results_data = client.get_lab_results(
                patient_id=patient.patient_id,
                start_date="2024-01-01"
            )

            if lab_results_data:
                print(f"\n검사 결과 수: {len(lab_results_data)}")

                from onechart_cloud.models import LabResult
                lab_results = [LabResult.from_dict(lr) for lr in lab_results_data]

                # 비정상 검사 결과만 필터링
                abnormal_results = [lr for lr in lab_results if lr.is_abnormal()]
                print(f"비정상 검사 결과 수: {len(abnormal_results)}")

    # 7. 환자 목록 조회
    all_patients_data = client.get_patients(limit=50)
    if all_patients_data:
        print(f"\n전체 환자 수: {len(all_patients_data)}")

        # DataFrame으로 변환
        all_patients = [Patient.from_dict(p) for p in all_patients_data]
        patients_df = DataProcessor.patients_to_dataframe(all_patients)

        print("\n환자 목록 미리보기:")
        print(patients_df[['name', 'chart_no', 'birth_date', 'age']].head())

else:
    print("인증 실패!")
