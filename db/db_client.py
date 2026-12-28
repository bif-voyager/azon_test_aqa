import logging

import psycopg
from psycopg.rows import dict_row

logger = logging.getLogger("azon_tests")


class DBClient:
    """Базовый класс работы с базой: соединение, запросы, логирование.

    В API-слое ту же роль играет CustomRequester - только там HTTP, а здесь SQL.
    """

    def __init__(self, conninfo):
        # autocommit=True: соединение не висит в открытой транзакции между запросами,
        # row_factory=dict_row: строка приходит словарём, а не кортежем
        self.connection = psycopg.connect(conninfo, row_factory=dict_row, autocommit=True)

    def fetch_one(self, query, params=None):
        """Одна строка словарём или None, если ничего не нашлось."""
        with self.connection.cursor() as cursor:
            cursor.execute(query, params)
            row = cursor.fetchone()

        self._log(query, params, "1 строка" if row else "строк нет")
        return row

    def fetch_all(self, query, params=None):
        """Список строк-словарей; пустой список, если ничего не нашлось."""
        with self.connection.cursor() as cursor:
            cursor.execute(query, params)
            rows = cursor.fetchall()

        self._log(query, params, f"строк: {len(rows)}")
        return rows

    def close(self):
        self.connection.close()

    def _log(self, query, params, result):
        # " ".join(split()) схлопывает многострочный SQL в одну строку лога
        logger.info("SQL: %s | параметры: %s | %s", " ".join(query.split()), params, result)