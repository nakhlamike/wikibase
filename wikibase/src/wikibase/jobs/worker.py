"""Celery application configuration for WikiBase background jobs."""

from celery import Celery

from wikibase.config import WikiBaseConfig

_config = WikiBaseConfig()

app = Celery("wikibase")

app.conf.update(
    broker_url=_config.redis_url,
    result_backend=_config.redis_url,

    # Serialization
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],

    # Timezone
    timezone="UTC",
    enable_utc=True,

    # Reliability
    task_acks_late=True,
    worker_prefetch_multiplier=1,

    # Result expiry (24 h)
    result_expires=86400,

    # Route tasks to dedicated queues so ingest work doesn't starve queries.
    task_routes={
        "wikibase.jobs.tasks.ingest_document": {"queue": "ingest"},
        "wikibase.jobs.tasks.run_lint": {"queue": "default"},
    },
    task_default_queue="default",

    # Queue declarations
    task_queues={
        "default": {"exchange": "default", "routing_key": "default"},
        "ingest": {"exchange": "ingest", "routing_key": "ingest"},
    },
)

# Auto-discover tasks in the wikibase.jobs package.
app.autodiscover_tasks(["wikibase.jobs"])
