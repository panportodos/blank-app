# 한차트클라우드 데이터 접근 라이브러리 사용 가이드

## 목차
1. [설치](#설치)
2. [기본 사용법](#기본-사용법)
3. [API 클라이언트](#api-클라이언트)
4. [데이터 모델](#데이터-모델)
5. [데이터 가공](#데이터-가공)
6. [Streamlit 앱 사용](#streamlit-앱-사용)

## 설치

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 설정 파일 생성

```bash
cp config.example.py config.py
```

`config.py` 파일을 열고 실제 API 정보로 수정하세요.

## 기본 사용법

### 클라이언트 초기화 및 인증

```python
from onechart_cloud import OneChartCloudClient

# 클라이언트 생성
client = OneChartCloudClient(
    api_url="https://api.onechart-cloud.com",
    api_key="your-api-key",
    api_secret="your-api-secret"
)

# 인증
if client.authenticate():
    print("인증 성공!")
else:
    print("인증 실패!")
```

### 환자 검색

```python
# 이름으로 검색
patients = client.search_patients("홍길동", search_type="name")

# 차트번호로 검색
patients = client.search_patients("12345", search_type="chart_no")

# 등록번호로 검색
patients = client.search_patients("20240101-1234567", search_type="registration_no")
```

### 환자 정보 조회

```python
from onechart_cloud.models import Patient

# 특정 환자 조회
patient_data = client.get_patient("patient_id_here")
patient = Patient.from_dict(patient_data)

# 환자 정보 출력
print(f"이름: {patient.name}")
print(f"나이: {patient.get_age()}세")
print(f"성별: {patient.gender}")
```

### 진료 기록 조회

```python
from onechart_cloud.models import MedicalRecord

# 환자의 진료 기록 조회
records_data = client.get_medical_records(
    patient_id="patient_id_here",
    start_date="2024-01-01",
    end_date="2024-12-31"
)

# MedicalRecord 객체로 변환
records = [MedicalRecord.from_dict(r) for r in records_data]

for record in records:
    print(f"방문일: {record.visit_date}")
    print(f"진료과: {record.department}")
    print(f"진단: {record.diagnosis}")
```

### 처방 조회

```python
from onechart_cloud.models import Prescription

# 처방 기록 조회
prescriptions_data = client.get_prescriptions(
    patient_id="patient_id_here",
    start_date="2024-01-01"
)

prescriptions = [Prescription.from_dict(p) for p in prescriptions_data]

for prescription in prescriptions:
    print(f"처방일: {prescription.prescription_date}")
    print(f"의사: {prescription.doctor_name}")
    print(f"약물: {prescription.medications}")
```

### 검사 결과 조회

```python
from onechart_cloud.models import LabResult

# 검사 결과 조회
lab_results_data = client.get_lab_results(
    patient_id="patient_id_here",
    start_date="2024-01-01"
)

lab_results = [LabResult.from_dict(lr) for lr in lab_results_data]

# 비정상 결과만 필터링
abnormal_results = [lr for lr in lab_results if lr.is_abnormal()]

for result in abnormal_results:
    print(f"검사명: {result.test_name}")
    print(f"결과값: {result.result_value} {result.result_unit}")
    print(f"정상범위: {result.reference_range}")
```

## API 클라이언트

### OneChartCloudClient 메소드

#### 인증
- `authenticate()`: API 인증 수행

#### 환자 관련
- `get_patient(patient_id)`: 특정 환자 정보 조회
- `get_patients(limit, offset, filters)`: 환자 목록 조회
- `search_patients(query, search_type)`: 환자 검색

#### 진료 기록
- `get_medical_records(patient_id, start_date, end_date)`: 진료 기록 조회

#### 처방
- `get_prescriptions(patient_id, start_date, end_date)`: 처방 기록 조회

#### 검사 결과
- `get_lab_results(patient_id, start_date, end_date)`: 검사 결과 조회

## 데이터 모델

### Patient (환자)

주요 속성:
- `patient_id`: 환자 ID
- `chart_no`: 차트번호
- `name`: 이름
- `birth_date`: 생년월일
- `gender`: 성별
- `phone`: 전화번호
- `address`: 주소

메소드:
- `get_age()`: 나이 계산
- `to_dict()`: 딕셔너리로 변환
- `from_dict(data)`: 딕셔너리에서 객체 생성

### MedicalRecord (진료 기록)

주요 속성:
- `record_id`: 기록 ID
- `patient_id`: 환자 ID
- `visit_date`: 방문일
- `department`: 진료과
- `doctor_name`: 담당 의사
- `diagnosis`: 진단명
- `treatment`: 치료 내용

### Prescription (처방)

주요 속성:
- `prescription_id`: 처방 ID
- `patient_id`: 환자 ID
- `prescription_date`: 처방일
- `doctor_name`: 처방 의사
- `medications`: 약물 목록
- `dosage_instructions`: 복용 방법

### LabResult (검사 결과)

주요 속성:
- `lab_result_id`: 검사 ID
- `patient_id`: 환자 ID
- `test_date`: 검사일
- `test_name`: 검사명
- `result_value`: 결과값
- `reference_range`: 정상범위
- `abnormal_flag`: 비정상 플래그

메소드:
- `is_abnormal()`: 비정상 여부 확인

## 데이터 가공

### DataProcessor 유틸리티

#### DataFrame 변환

```python
from onechart_cloud import DataProcessor

# 환자 목록을 DataFrame으로
patients_df = DataProcessor.patients_to_dataframe(patients)

# 진료 기록을 DataFrame으로
records_df = DataProcessor.medical_records_to_dataframe(records)

# 처방을 DataFrame으로
prescriptions_df = DataProcessor.prescriptions_to_dataframe(prescriptions)

# 검사 결과를 DataFrame으로
lab_results_df = DataProcessor.lab_results_to_dataframe(lab_results)
```

#### 데이터 필터링

```python
# 날짜 범위로 필터링
filtered_df = DataProcessor.filter_by_date_range(
    df=records_df,
    date_column='visit_date',
    start_date='2024-01-01',
    end_date='2024-12-31'
)
```

#### 통계 및 집계

```python
# 진료과별 통계
dept_stats = DataProcessor.aggregate_by_department(records_df)

# 진단명별 통계
diagnosis_stats = DataProcessor.aggregate_by_diagnosis(records_df)

# 자주 처방되는 약물
frequent_meds = DataProcessor.get_frequent_medications(prescriptions_df, top_n=10)

# 비정상 검사 결과
abnormal_df = DataProcessor.get_abnormal_lab_results(lab_results_df)
```

#### 방문 빈도 계산

```python
visit_freq = DataProcessor.calculate_visit_frequency(records_df, patient_id)

print(f"총 방문 횟수: {visit_freq['total_visits']}")
print(f"첫 방문: {visit_freq['first_visit']}")
print(f"마지막 방문: {visit_freq['last_visit']}")
print(f"평균 방문 간격: {visit_freq['avg_interval_days']}일")
```

#### 데이터 통합

```python
# 환자의 모든 데이터 통합
integrated_data = DataProcessor.merge_patient_data(
    patient=patient,
    medical_records=records,
    prescriptions=prescriptions,
    lab_results=lab_results
)
```

#### 데이터 내보내기

```python
# CSV로 저장
DataProcessor.export_to_csv(patients_df, "patients.csv")

# Excel로 저장
DataProcessor.export_to_excel(records_df, "records.xlsx", sheet_name="진료기록")
```

## Streamlit 앱 사용

### 실행 방법

```bash
streamlit run streamlit_app.py
```

### 기능

1. **환자 검색**
   - 이름, 차트번호, 등록번호로 검색
   - 검색 결과에서 진료 기록 바로 확인

2. **데이터 분석**
   - 환자 데이터 로드 및 기본 통계
   - 성별 분포, 연령대 분포 시각화
   - 환자 목록 테이블 뷰

3. **통계**
   - 특정 환자의 진료, 처방, 검사 통계
   - 기간별 필터링
   - 진료과별 방문 횟수 차트

4. **데이터 내보내기**
   - CSV 또는 Excel 형식으로 다운로드
   - 현재 로드된 데이터 내보내기

## 예제 코드

### 1. 기본 사용 예제

```bash
python examples/basic_usage.py
```

### 2. 데이터 분석 예제

```bash
python examples/data_analysis.py
```

## 주의사항

1. **API 키 보안**
   - API 키와 시크릿을 절대 공개 저장소에 커밋하지 마세요
   - `.gitignore`에 `config.py` 추가 권장

2. **데이터 개인정보**
   - 환자 데이터는 민감한 개인정보입니다
   - 관련 법규(개인정보보호법, 의료법 등)를 준수하세요
   - 데이터 처리 시 적절한 보안 조치를 취하세요

3. **API 사용량**
   - API 호출 제한을 확인하고 준수하세요
   - 대량 데이터 조회 시 페이징 사용을 권장합니다

4. **에러 처리**
   - 네트워크 오류, 인증 실패 등에 대한 적절한 처리를 구현하세요
   - 로그를 확인하여 문제를 진단하세요

## 문제 해결

### 인증 실패
- API 키와 시크릿이 올바른지 확인
- API URL이 정확한지 확인
- 네트워크 연결 상태 확인

### 데이터 조회 실패
- 환자 ID가 유효한지 확인
- 날짜 형식이 YYYY-MM-DD인지 확인
- API 사용 권한이 있는지 확인

### 성능 이슈
- 페이징을 사용하여 데이터를 분할 조회
- 필요한 필드만 조회하도록 필터 사용
- 캐싱 기능 활용 고려
