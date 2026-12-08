import logging
import time
from contextlib import contextmanager
from functools import wraps

from django.conf import settings
from django.db import connection
from django.test.utils import CaptureQueriesContext

logger = logging.getLogger("perf")


@contextmanager
def measure(name: str, bucket: dict):
    """Misst einen Codeblock in Millisekunden und legt das Ergebnis in bucket ab."""
    start = time.perf_counter()
    try:
        yield
    finally:
        bucket[name] = (time.perf_counter() - start) * 1000


def timed_view(func):
    """
    Dekorator für ViewSet-Methoden (list, retrieve, ...).
    Misst Gesamtzeit + Teilschritte (über measure) + Anzahl der DB-Queries.
    Ergebnis: Logzeile + Response-Header 'Server-Timing' (im Browser-DevTools
    unter Network -> Timing sichtbar) + 'X-DB-Queries'.
    """
    @wraps(func)
    def wrapper(self, request, *args, **kwargs):
        timings: dict = {}
        request.timings = timings

        if not settings.DEBUG:
            return func(self, request, *args, **kwargs)

        with CaptureQueriesContext(connection) as ctx:
            start = time.perf_counter()
            response = func(self, request, *args, **kwargs)
            timings["total"] = (time.perf_counter() - start) * 1000

        query_count = len(ctx)
        db_ms = sum(float(q["time"]) for q in ctx.captured_queries) * 1000
        timings["db"] = db_ms

        response["Server-Timing"] = ", ".join(
            f"{name};dur={ms:.1f}" for name, ms in timings.items()
        )
        response["X-DB-Queries"] = str(query_count)

        logger.info(
            "%s.%s | lang=%s | queries=%d | %s",
            self.__class__.__name__,
            func.__name__,
            request.headers.get("Accept-Language", "-"),
            query_count,
            " | ".join(f"{k}={v:.1f}ms" for k, v in timings.items()),
        )
        return response

    return wrapper