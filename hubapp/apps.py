from django.apps import AppConfig
import warnings


class HubappConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "hubapp"

    def ready(self):
        import hubapp.signals  # noqa: F401
        
        # Enable WAL mode for SQLite to allow multiple concurrent users
        from django.db import connection
        from django.db.utils import ProgrammingError
        
        if connection.vendor == "sqlite":
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    with connection.cursor() as cursor:
                        cursor.execute("PRAGMA journal_mode=WAL")
                        cursor.execute("PRAGMA synchronous=NORMAL")
                        cursor.execute("PRAGMA cache_size=10000")
                        cursor.execute("PRAGMA temp_store=MEMORY")
            except (ProgrammingError, Exception):
                pass  # Database not ready yet, will be configured on first use
