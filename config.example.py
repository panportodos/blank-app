"""
한차트클라우드 설정 파일 예제

실제 사용 시 이 파일을 config.py로 복사하고
실제 값으로 수정하세요.
"""

# API 설정
ONECHART_API_URL = "https://api.onechart-cloud.com"
ONECHART_API_KEY = "your-api-key-here"
ONECHART_API_SECRET = "your-api-secret-here"

# 타임아웃 설정 (초)
API_TIMEOUT = 30

# 페이징 설정
DEFAULT_PAGE_SIZE = 100
MAX_PAGE_SIZE = 1000

# 로깅 설정
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FILE = "onechart_cloud.log"

# 데이터 내보내기 설정
EXPORT_DIRECTORY = "./exports"
CSV_ENCODING = "utf-8-sig"

# 캐시 설정 (선택사항)
ENABLE_CACHE = False
CACHE_TTL = 300  # 초
