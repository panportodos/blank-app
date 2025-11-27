import streamlit as st
import pandas as pd
from onechart_cloud import OneChartCloudClient, DataProcessor
from onechart_cloud.models import Patient, MedicalRecord, Prescription, LabResult

st.set_page_config(page_title="한차트클라우드 데이터 분석", page_icon="🏥", layout="wide")

st.title("🏥 한차트클라우드 환자 데이터 분석")

# 사이드바: API 설정
st.sidebar.header("API 설정")

api_url = st.sidebar.text_input(
    "API URL",
    value="https://api.onechart-cloud.com",
    help="한차트클라우드 API 엔드포인트 URL"
)

api_key = st.sidebar.text_input(
    "API Key",
    type="password",
    help="한차트클라우드 API 키"
)

api_secret = st.sidebar.text_input(
    "API Secret",
    type="password",
    help="한차트클라우드 API 시크릿"
)

# 세션 상태 초기화
if 'client' not in st.session_state:
    st.session_state.client = None
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False

# 인증 버튼
if st.sidebar.button("🔐 인증"):
    if api_url and api_key and api_secret:
        client = OneChartCloudClient(
            api_url=api_url,
            api_key=api_key,
            api_secret=api_secret
        )

        if client.authenticate():
            st.session_state.client = client
            st.session_state.authenticated = True
            st.sidebar.success("✅ 인증 성공!")
        else:
            st.sidebar.error("❌ 인증 실패!")
    else:
        st.sidebar.warning("⚠️ 모든 필드를 입력해주세요.")

# 메인 컨텐츠
if st.session_state.authenticated and st.session_state.client:
    client = st.session_state.client

    # 탭 구성
    tab1, tab2, tab3, tab4 = st.tabs(["🔍 환자 검색", "📊 데이터 분석", "📈 통계", "💾 데이터 내보내기"])

    # 탭 1: 환자 검색
    with tab1:
        st.header("환자 검색")

        col1, col2 = st.columns([3, 1])
        with col1:
            search_query = st.text_input("검색어", placeholder="환자 이름 또는 차트번호 입력")
        with col2:
            search_type = st.selectbox("검색 타입", ["name", "chart_no", "registration_no"])

        if st.button("🔍 검색"):
            if search_query:
                with st.spinner("검색 중..."):
                    patients_data = client.search_patients(search_query, search_type)

                    if patients_data:
                        patients = [Patient.from_dict(p) for p in patients_data]
                        st.success(f"✅ {len(patients)}명의 환자를 찾았습니다.")

                        # 검색 결과 표시
                        for patient in patients:
                            with st.expander(f"👤 {patient.name} ({patient.chart_no})"):
                                col1, col2 = st.columns(2)

                                with col1:
                                    st.write(f"**생년월일:** {patient.birth_date}")
                                    st.write(f"**나이:** {patient.get_age()}세")
                                    st.write(f"**성별:** {patient.gender}")
                                    st.write(f"**전화번호:** {patient.phone or 'N/A'}")

                                with col2:
                                    st.write(f"**주소:** {patient.address or 'N/A'}")
                                    st.write(f"**이메일:** {patient.email or 'N/A'}")
                                    st.write(f"**혈액형:** {patient.blood_type or 'N/A'}")

                                if patient.allergies:
                                    st.write(f"**알레르기:** {', '.join(patient.allergies)}")

                                # 환자 세부 정보 조회
                                if st.button(f"진료 기록 보기", key=f"view_{patient.patient_id}"):
                                    records_data = client.get_medical_records(patient.patient_id)
                                    if records_data:
                                        records = [MedicalRecord.from_dict(r) for r in records_data]
                                        records_df = DataProcessor.medical_records_to_dataframe(records)
                                        st.dataframe(records_df[['visit_date', 'department', 'doctor_name', 'diagnosis']])
                    else:
                        st.warning("⚠️ 검색 결과가 없습니다.")
            else:
                st.warning("⚠️ 검색어를 입력해주세요.")

    # 탭 2: 데이터 분석
    with tab2:
        st.header("환자 데이터 분석")

        limit = st.slider("조회할 환자 수", 10, 500, 100)

        if st.button("📊 데이터 로드"):
            with st.spinner("데이터 로딩 중..."):
                patients_data = client.get_patients(limit=limit)

                if patients_data:
                    patients = [Patient.from_dict(p) for p in patients_data]
                    patients_df = DataProcessor.patients_to_dataframe(patients)

                    st.session_state.patients_df = patients_df
                    st.success(f"✅ {len(patients)}명의 환자 데이터를 로드했습니다.")

                    # 기본 통계
                    st.subheader("기본 통계")

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("총 환자 수", len(patients_df))
                    with col2:
                        avg_age = patients_df['age'].mean()
                        st.metric("평균 연령", f"{avg_age:.1f}세" if pd.notna(avg_age) else "N/A")
                    with col3:
                        gender_counts = patients_df['gender'].value_counts()
                        st.metric("남성/여성 비율", f"{gender_counts.get('M', 0)}/{gender_counts.get('F', 0)}")

                    # 환자 목록 표시
                    st.subheader("환자 목록")
                    st.dataframe(
                        patients_df[['name', 'chart_no', 'birth_date', 'age', 'gender', 'phone']],
                        use_container_width=True
                    )

        # 저장된 데이터가 있으면 차트 표시
        if 'patients_df' in st.session_state:
            patients_df = st.session_state.patients_df

            st.subheader("시각화")

            col1, col2 = st.columns(2)

            with col1:
                # 성별 분포
                if 'gender' in patients_df.columns:
                    st.write("**성별 분포**")
                    gender_chart_data = patients_df['gender'].value_counts()
                    st.bar_chart(gender_chart_data)

            with col2:
                # 연령대 분포
                if 'age' in patients_df.columns:
                    st.write("**연령대 분포**")
                    patients_df['age_group'] = patients_df['age'].apply(
                        lambda x: f"{(x//10)*10}대" if pd.notna(x) else "미상"
                    )
                    age_chart_data = patients_df['age_group'].value_counts().sort_index()
                    st.bar_chart(age_chart_data)

    # 탭 3: 통계
    with tab3:
        st.header("진료 통계")

        st.info("💡 환자를 선택하여 상세 통계를 확인하세요.")

        # 환자 선택
        if 'patients_df' in st.session_state:
            patients_df = st.session_state.patients_df
            patient_options = {f"{row['name']} ({row['chart_no']})": row['patient_id']
                             for _, row in patients_df.iterrows()}

            selected_patient = st.selectbox("환자 선택", options=list(patient_options.keys()))

            if selected_patient:
                patient_id = patient_options[selected_patient]

                # 날짜 범위 설정
                col1, col2 = st.columns(2)
                with col1:
                    start_date = st.date_input("시작 날짜")
                with col2:
                    end_date = st.date_input("종료 날짜")

                if st.button("📈 통계 조회"):
                    with st.spinner("통계 생성 중..."):
                        # 진료 기록
                        records_data = client.get_medical_records(
                            patient_id,
                            start_date=start_date.strftime("%Y-%m-%d"),
                            end_date=end_date.strftime("%Y-%m-%d")
                        )

                        # 처방 기록
                        prescriptions_data = client.get_prescriptions(
                            patient_id,
                            start_date=start_date.strftime("%Y-%m-%d"),
                            end_date=end_date.strftime("%Y-%m-%d")
                        )

                        # 검사 결과
                        lab_results_data = client.get_lab_results(
                            patient_id,
                            start_date=start_date.strftime("%Y-%m-%d"),
                            end_date=end_date.strftime("%Y-%m-%d")
                        )

                        # 통계 표시
                        col1, col2, col3 = st.columns(3)

                        with col1:
                            st.metric("진료 횟수", len(records_data) if records_data else 0)
                        with col2:
                            st.metric("처방 건수", len(prescriptions_data) if prescriptions_data else 0)
                        with col3:
                            st.metric("검사 건수", len(lab_results_data) if lab_results_data else 0)

                        # 진료 기록 상세
                        if records_data:
                            st.subheader("진료 기록")
                            records = [MedicalRecord.from_dict(r) for r in records_data]
                            records_df = DataProcessor.medical_records_to_dataframe(records)
                            st.dataframe(records_df, use_container_width=True)

                            # 진료과별 통계
                            dept_stats = DataProcessor.aggregate_by_department(records_df)
                            if not dept_stats.empty:
                                st.write("**진료과별 방문 횟수**")
                                st.bar_chart(dept_stats.set_index('department')['visit_count'])
        else:
            st.warning("⚠️ 먼저 '데이터 분석' 탭에서 데이터를 로드해주세요.")

    # 탭 4: 데이터 내보내기
    with tab4:
        st.header("데이터 내보내기")

        if 'patients_df' in st.session_state:
            patients_df = st.session_state.patients_df

            export_format = st.radio("내보내기 형식", ["CSV", "Excel"])

            if export_format == "CSV":
                csv = patients_df.to_csv(index=False, encoding='utf-8-sig')
                st.download_button(
                    label="📥 CSV 다운로드",
                    data=csv,
                    file_name="patients_export.csv",
                    mime="text/csv"
                )
            else:
                # Excel은 버퍼를 사용해야 함
                from io import BytesIO
                buffer = BytesIO()
                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                    patients_df.to_excel(writer, sheet_name='환자목록', index=False)

                st.download_button(
                    label="📥 Excel 다운로드",
                    data=buffer.getvalue(),
                    file_name="patients_export.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

            st.success("✅ 다운로드 버튼을 클릭하여 데이터를 내보내세요.")
        else:
            st.warning("⚠️ 먼저 '데이터 분석' 탭에서 데이터를 로드해주세요.")

else:
    st.info("👈 왼쪽 사이드바에서 API 정보를 입력하고 인증해주세요.")

    # 사용 안내
    st.header("사용 방법")
    st.markdown("""
    1. **왼쪽 사이드바**에 한차트클라우드 API 정보를 입력합니다.
       - API URL
       - API Key
       - API Secret

    2. **🔐 인증** 버튼을 클릭하여 인증합니다.

    3. 인증 후 다음 기능을 사용할 수 있습니다:
       - **환자 검색**: 이름, 차트번호 등으로 환자 검색
       - **데이터 분석**: 환자 데이터 로드 및 기본 통계 확인
       - **통계**: 특정 환자의 진료, 처방, 검사 통계
       - **데이터 내보내기**: CSV 또는 Excel 형식으로 데이터 다운로드
    """)
