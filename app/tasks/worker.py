from arq import run_worker
from arq.connections import RedisSettings
from app.core.config import settings
from app.tasks.jobs import sync_crm_from_users

class WorkerSettings:
    functions = [sync_crm_from_users]
    redis_settings = RedisSettings.from_dsn(settings.REDIS_URL)

if __name__ == '__main__':
    run_worker(WorkerSettings)
