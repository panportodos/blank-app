# 🏥 한차트클라우드 데이터 접근 라이브러리

한차트클라우드 API를 통해 환자 데이터에 접근하고 가공하기 위한 Python 라이브러리입니다.

## 주요 기능

- ✅ **한차트클라우드 API 클라이언트**: 인증, 환자 조회, 진료 기록, 처방, 검사 결과 조회
- ✅ **데이터 모델**: Patient, MedicalRecord, Prescription, LabResult 등
- ✅ **데이터 가공 유틸리티**: Pandas DataFrame 변환, 통계, 집계, 필터링
- ✅ **Streamlit 웹 앱**: 브라우저에서 환자 데이터 조회 및 분석
- ✅ **데이터 내보내기**: CSV, Excel 형식 지원

## 프로젝트 구조

```
.
├── onechart_cloud/          # 메인 패키지
│   ├── __init__.py         # 패키지 초기화
│   ├── client.py           # API 클라이언트
│   ├── models.py           # 데이터 모델
│   └── utils.py            # 데이터 가공 유틸리티
├── examples/               # 사용 예제
│   ├── basic_usage.py      # 기본 사용법
│   └── data_analysis.py    # 데이터 분석 예제
├── streamlit_app.py        # Streamlit 웹 앱
├── config.example.py       # 설정 파일 예제
├── requirements.txt        # Python 패키지 의존성
├── USAGE.md               # 상세 사용 가이드
└── README.md              # 이 파일
```

## 설치 및 설정

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 설정 파일 생성

```bash
cp config.example.py config.py
```

`config.py` 파일을 편집하여 실제 API 정보를 입력하세요:

```python
ONECHART_API_URL = "https://api.onechart-cloud.com"
ONECHART_API_KEY = "your-api-key-here"
ONECHART_API_SECRET = "your-api-secret-here"
```

## 빠른 시작

### Python 코드로 사용하기

```python
from onechart_cloud import OneChartCloudClient, Patient, DataProcessor

# 1. 클라이언트 초기화 및 인증
client = OneChartCloudClient(
    api_url="https://api.onechart-cloud.com",
    api_key="your-api-key",
    api_secret="your-api-secret"
)
client.authenticate()

# 2. 환자 검색
patients_data = client.search_patients("홍길동", search_type="name")
patients = [Patient.from_dict(p) for p in patients_data]

# 3. 진료 기록 조회
records_data = client.get_medical_records(
    patient_id=patients[0].patient_id,
    start_date="2024-01-01",
    end_date="2024-12-31"
)

# 4. 데이터 분석
from onechart_cloud.models import MedicalRecord
records = [MedicalRecord.from_dict(r) for r in records_data]
records_df = DataProcessor.medical_records_to_dataframe(records)

# 진료과별 통계
dept_stats = DataProcessor.aggregate_by_department(records_df)
print(dept_stats)
```

### Streamlit 웹 앱 실행

```bash
streamlit run streamlit_app.py
```

브라우저가 자동으로 열리며 다음 기능을 사용할 수 있습니다:

- 🔍 **환자 검색**: 이름, 차트번호로 검색
- 📊 **데이터 분석**: 환자 통계 및 시각화
- 📈 **통계**: 진료과별, 진단명별 통계
- 💾 **데이터 내보내기**: CSV, Excel 다운로드

## 사용 예제

### 기본 사용법

```bash
python examples/basic_usage.py
```

### 데이터 분석

```bash
python examples/data_analysis.py
```

## 주요 API

### OneChartCloudClient

```python
# 환자 관련
client.get_patient(patient_id)                          # 특정 환자 조회
client.get_patients(limit=100)                          # 환자 목록 조회
client.search_patients(query, search_type="name")       # 환자 검색

# 진료 기록
client.get_medical_records(patient_id, start_date, end_date)

# 처방
client.get_prescriptions(patient_id, start_date, end_date)

# 검사 결과
client.get_lab_results(patient_id, start_date, end_date)
```

### DataProcessor

```python
# DataFrame 변환
DataProcessor.patients_to_dataframe(patients)
DataProcessor.medical_records_to_dataframe(records)
DataProcessor.prescriptions_to_dataframe(prescriptions)
DataProcessor.lab_results_to_dataframe(lab_results)

# 통계 및 분석
DataProcessor.aggregate_by_department(records_df)
DataProcessor.aggregate_by_diagnosis(records_df)
DataProcessor.get_frequent_medications(prescriptions_df)
DataProcessor.get_abnormal_lab_results(lab_results_df)

# 데이터 내보내기
DataProcessor.export_to_csv(df, "output.csv")
DataProcessor.export_to_excel(df, "output.xlsx")
```

## 상세 문서

자세한 사용법은 [USAGE.md](USAGE.md)를 참조하세요.

## 보안 및 개인정보 보호

- ⚠️ API 키와 시크릿을 공개 저장소에 커밋하지 마세요
- ⚠️ 환자 데이터는 개인정보보호법, 의료법 등 관련 법규를 준수하여 처리하세요
- ⚠️ 데이터 처리 시 적절한 보안 조치를 취하세요

## 라이선스

이 프로젝트는 MIT 라이선스로 배포됩니다. 자세한 내용은 [LICENSE](LICENSE) 파일을 참조하세요.

## 문의

문제가 발생하거나 질문이 있으시면 Issue를 등록해주세요.
