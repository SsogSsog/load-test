from locust import HttpUser, task, between
import random

class StockApiUser(HttpUser):
    """
    주식 검색 서비스 부하 테스트

    목표:
    - 전체: 100 TPS
    - 자동검색: 59 TPS (59%)
    - 종목 상세: 24 TPS (24%)
    - 스크리너: 18 TPS (18%)
    """

    # 요청 간 대기 시간 (0.3~0.7초, 평균 0.5초)
    wait_time = between(0.3, 0.7)

    # 테스트 대상 서버
    host = "http://localhost:8080"

    # 실제 존재하는 종목 코드 (테스트용)
    stock_codes = [
        "005930",  # 삼성전자
        "000660",  # SK하이닉스
        "035720",  # 카카오
        "051910",  # LG화학
        "035420",  # NAVER
        "006400",  # 삼성SDI
        "207940",  # 삼성바이오로직스
        "005380",  # 현대차
        "068270",  # 셀트리온
        "028260",  # 삼성물산
    ]

    # 자동검색 키워드 (타이핑 시뮬레이션)
    search_keywords = [
        "삼",
        "삼성",
        "삼성전",
        "삼성전자",
        "SK",
        "SK하",
        "SK하이",
        "카",
        "카카",
        "카카오",
        "현",
        "현대",
        "LG",
        "네",
        "네이",
        "네이버",
    ]

    @task(59)  # 가중치 59 (59%)
    def autocomplete_search(self):
        """
        자동검색 API (가장 빈번)
        사용자가 검색창에 타이핑할 때마다 호출
        """
        keyword = random.choice(self.search_keywords)
        with self.client.get(
            f"/stock/search/autocomplete?keyword={keyword}",
            catch_response=True,
            name="/stock/search/autocomplete"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed: {response.status_code}")

    @task(24)  # 가중치 24 (24%)
    def stock_detail(self):
        """
        종목 상세 조회 API
        사용자가 종목을 선택하여 상세 정보 확인
        """
        stock_code = random.choice(self.stock_codes)
        with self.client.get(
            f"/stock/{stock_code}/overview",
            catch_response=True,
            name="/stock/{code}/overview"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed: {response.status_code}")

    @task(18)  # 가중치 18 (18%)
    def screener(self):
        """
        스크리너 검색 API
        사용자가 조건을 설정하여 종목 필터링
        """
        # 다양한 검색 조건 시뮬레이션
        conditions = [
            {   
            "stockPriceRange": "FROM_1000_TO_5000",
            "marketCapBucket": "SMALL_CAP",
            "per": {"min": 0, "max": 20},
            "roe": {"min": 5, "max": None}
            },
            {
            "stockPriceRange": "FROM_10000_TO_30000",
            "marketCapBucket": "MID_CAP",
            "per": {"min": 0, "max": 15},
            "roe": {"min": 0, "max": 2}
            },
            {
            "stockPriceRange": "FROM_30000_TO_100000",
            "marketCapBucket": "LARGE_CAP",
            "roe": {"min": 10, "max": None},
            "debtRatio": {"min": 0, "max": 100}
            },
            {
            "marketCapBucket": "LARGE_CAP",
            "per": {"min": 0, "max": 10},
            "roe": {"min": 15, "max": None}
            },
        ]


        condition = random.choice(conditions)
        with self.client.post(
            "/stock-metric/screener",
            json=condition,
            catch_response=True,
            name="/stock-metric/screener"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed: {response.status_code}")

# 추가 시나리오: 헤비 유저 (검색 집중)
class HeavySearchUser(HttpUser):
    """
    검색을 많이 하는 파워 유저
    전체 사용자의 20% 정도
    """
    wait_time = between(0.1, 0.3)
    host = "http://localhost:8080"

    search_keywords = [
        "삼", "삼성", "삼성전", "SK", "카", "카카",
        "현", "LG", "네", "셀", "하"
    ]

    @task
    def rapid_autocomplete(self):
        """빠른 연속 자동검색"""
        keyword = random.choice(self.search_keywords)
        self.client.get(f"/stock/search/autocomplete?keyword={keyword}")