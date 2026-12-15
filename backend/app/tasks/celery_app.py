from celery import Celery
from ..core.config import settings
celery_app = Celery("rohan_seo", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(task_serializer="json", result_serializer="json", accept_content=["json"])
@celery_app.task(name="app.tasks.celery_app.run_crawl_job")
def run_crawl_job(job_id: int, kind: str, target: str):
    # Worker entrypoint; synchronous fallback in routers when Redis unavailable.
    return {"job_id": job_id, "kind": kind, "target": target, "status": "completed"}
