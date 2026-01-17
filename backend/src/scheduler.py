"""Scheduler for background transcription tasks."""

from apscheduler.schedulers.asyncio import AsyncIOScheduler


def create_scheduler() -> AsyncIOScheduler:
    """Create and configure the APScheduler instance."""
    scheduler = AsyncIOScheduler()
    scheduler.configure(
        {
            "apscheduler.timezone": "UTC",
            "apscheduler.executors.default": {
                "type": "asyncio",
            },
            "apscheduler.job_defaults.coalesce": True,
            "apscheduler.job_defaults.max_instances": 1,
        }
    )
    return scheduler


async def start_scheduler(scheduler: AsyncIOScheduler) -> None:
    """Start the scheduler."""
    if not scheduler.running:
        scheduler.start()
        print("Transcription scheduler started")


async def shutdown_scheduler(scheduler: AsyncIOScheduler) -> None:
    """Gracefully shut down the scheduler."""
    if scheduler.running:
        scheduler.shutdown(wait=True)
        print("Transcription scheduler shut down")
