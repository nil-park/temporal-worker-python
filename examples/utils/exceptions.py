class NonRetryableError(Exception):
    """재시도해도 성공할 수 없는 오류.

    입력 검증 실패, 설정 오류, 비즈니스 로직 위반 등
    재시도가 무의미한 경우에 사용한다.

    사용법:
        raise NonRetryableError from ValueError("Invalid input")
    """
