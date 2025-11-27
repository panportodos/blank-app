"""
한차트클라우드 API 클라이언트
"""

import requests
from typing import Dict, List, Optional, Any
from datetime import datetime
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OneChartCloudClient:
    """한차트클라우드 API 클라이언트"""

    def __init__(
        self,
        api_url: str,
        api_key: str,
        api_secret: str,
        timeout: int = 30
    ):
        """
        클라이언트 초기화

        Args:
            api_url: API 엔드포인트 URL
            api_key: API 키
            api_secret: API 시크릿
            timeout: 요청 타임아웃 (초)
        """
        self.api_url = api_url.rstrip('/')
        self.api_key = api_key
        self.api_secret = api_secret
        self.timeout = timeout
        self.session = requests.Session()
        self._access_token = None
        self._token_expires_at = None

    def _get_headers(self) -> Dict[str, str]:
        """API 요청 헤더 생성"""
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        if self._access_token:
            headers["Authorization"] = f"Bearer {self._access_token}"

        return headers

    def authenticate(self) -> bool:
        """
        API 인증 수행

        Returns:
            인증 성공 여부
        """
        try:
            response = self.session.post(
                f"{self.api_url}/auth/token",
                json={
                    "api_key": self.api_key,
                    "api_secret": self.api_secret
                },
                headers={"Content-Type": "application/json"},
                timeout=self.timeout
            )

            if response.status_code == 200:
                data = response.json()
                self._access_token = data.get("access_token")
                expires_in = data.get("expires_in", 3600)
                self._token_expires_at = datetime.now().timestamp() + expires_in
                logger.info("인증 성공")
                return True
            else:
                logger.error(f"인증 실패: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"인증 중 오류 발생: {str(e)}")
            return False

    def _ensure_authenticated(self):
        """인증 상태 확인 및 갱신"""
        if not self._access_token or \
           (self._token_expires_at and datetime.now().timestamp() >= self._token_expires_at):
            self.authenticate()

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        data: Optional[Dict] = None
    ) -> Optional[Dict]:
        """
        API 요청 수행

        Args:
            method: HTTP 메소드
            endpoint: API 엔드포인트
            params: 쿼리 파라미터
            data: 요청 바디 데이터

        Returns:
            응답 데이터
        """
        self._ensure_authenticated()

        url = f"{self.api_url}/{endpoint.lstrip('/')}"

        try:
            response = self.session.request(
                method=method,
                url=url,
                headers=self._get_headers(),
                params=params,
                json=data,
                timeout=self.timeout
            )

            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"요청 실패: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            logger.error(f"요청 중 오류 발생: {str(e)}")
            return None

    def get_patient(self, patient_id: str) -> Optional[Dict]:
        """
        환자 정보 조회

        Args:
            patient_id: 환자 ID

        Returns:
            환자 정보
        """
        return self._request("GET", f"/patients/{patient_id}")

    def get_patients(
        self,
        limit: int = 100,
        offset: int = 0,
        filters: Optional[Dict] = None
    ) -> Optional[List[Dict]]:
        """
        환자 목록 조회

        Args:
            limit: 조회 개수
            offset: 오프셋
            filters: 필터 조건

        Returns:
            환자 목록
        """
        params = {
            "limit": limit,
            "offset": offset
        }

        if filters:
            params.update(filters)

        result = self._request("GET", "/patients", params=params)
        return result.get("data", []) if result else None

    def get_medical_records(
        self,
        patient_id: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Optional[List[Dict]]:
        """
        환자의 진료 기록 조회

        Args:
            patient_id: 환자 ID
            start_date: 시작 날짜 (YYYY-MM-DD)
            end_date: 종료 날짜 (YYYY-MM-DD)

        Returns:
            진료 기록 목록
        """
        params = {}
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date

        result = self._request(
            "GET",
            f"/patients/{patient_id}/medical-records",
            params=params
        )
        return result.get("data", []) if result else None

    def get_prescriptions(
        self,
        patient_id: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Optional[List[Dict]]:
        """
        환자의 처방 기록 조회

        Args:
            patient_id: 환자 ID
            start_date: 시작 날짜 (YYYY-MM-DD)
            end_date: 종료 날짜 (YYYY-MM-DD)

        Returns:
            처방 기록 목록
        """
        params = {}
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date

        result = self._request(
            "GET",
            f"/patients/{patient_id}/prescriptions",
            params=params
        )
        return result.get("data", []) if result else None

    def get_lab_results(
        self,
        patient_id: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Optional[List[Dict]]:
        """
        환자의 검사 결과 조회

        Args:
            patient_id: 환자 ID
            start_date: 시작 날짜 (YYYY-MM-DD)
            end_date: 종료 날짜 (YYYY-MM-DD)

        Returns:
            검사 결과 목록
        """
        params = {}
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date

        result = self._request(
            "GET",
            f"/patients/{patient_id}/lab-results",
            params=params
        )
        return result.get("data", []) if result else None

    def search_patients(self, query: str, search_type: str = "name") -> Optional[List[Dict]]:
        """
        환자 검색

        Args:
            query: 검색어
            search_type: 검색 타입 (name, chart_no, registration_no)

        Returns:
            검색 결과
        """
        params = {
            "query": query,
            "search_type": search_type
        }

        result = self._request("GET", "/patients/search", params=params)
        return result.get("data", []) if result else None
