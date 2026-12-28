import logging
import json
from pydantic import BaseModel

DEFAULT_TIMEOUT = 10

logger = logging.getLogger("azon_tests")


class CustomRequester:
    """Базовый класс всех API-клиентов: отправка запросов и проверка статуса."""

    def __init__(self, session, base_url):
        self.session = session
        self.base_url = base_url

    def send_request(self, method, endpoint, expected_status=200, **kwargs):
        url = f"{self.base_url}{endpoint}"
        kwargs.setdefault("timeout", DEFAULT_TIMEOUT)

        if isinstance(kwargs.get("json"), BaseModel):
            kwargs["json"] = kwargs["json"].model_dump(mode="json", exclude_none=True)

        response = self.session.request(method, url, **kwargs)

        self._log_request_and_response(response)

        if response.status_code != expected_status:
            raise AssertionError(
                f"{method} {url}: ожидали статус {expected_status}, "
                f"получили {response.status_code}. Тело ответа: {response.text}"
            )

        return response

    def _log_request_and_response(self, response):
        request = response.request
        hidden_body = self._mask_body_for_log(request.body)

        logger.info("--> %s %s", request.method, request.url)

        if hidden_body:
            logger.info("    тело запроса: %s", hidden_body)

        logger.info(
            "<-- %s за %.2f с: %s",
            response.status_code,
            response.elapsed.total_seconds(),
            response.text[:500],
        )

    def _update_session_headers(self, **headers):
        self.session.headers.update(headers)

    def get_health(self, expected_status=200):
        return self.send_request(
            "GET",
            "/health",
            expected_status=expected_status
        )

    def _mask_body_for_log(self, body):

        if not body:
            return body

        data = json.loads(body)

        if "password" in data:
            data["password"] = "***"

        hidden_body = json.dumps(data)

        return hidden_body