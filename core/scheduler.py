"""
⏰ Scheduler — Periodic job search automation.
Uses APScheduler to run job searches on a schedule.
"""

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger

from utils.logger import setup_logger

logger = setup_logger("scheduler")


INTERVAL_MAP = {
    "daily": {"hours": 24},
    "12h": {"hours": 12},
    "6h": {"hours": 6},
}


def start_scheduler(interval: str = "daily", search_func=None) -> None:
    """
    Start the job scheduler.

    Args:
        interval: How often to run — 'daily', '12h', or '6h'
        search_func: The search function to execute on schedule
    """
    if search_func is None:
        logger.error("No search function provided to scheduler")
        return

    scheduler = BlockingScheduler()

    interval_kwargs = INTERVAL_MAP.get(interval, {"hours": 24})

    scheduler.add_job(
        search_func,
        trigger=IntervalTrigger(**interval_kwargs),
        id="job_search",
        name=f"Auto Job Search (every {interval})",
        replace_existing=True,
    )

    logger.info(f"⏰ Scheduler started — running every {interval}")
    logger.info("Press Ctrl+C to stop")

    try:
        # Run once immediately, then on schedule
        search_func(None)
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
        logger.info("⏹️ Scheduler stopped")


def stop_scheduler(scheduler: BlockingScheduler) -> None:
    """Stop the running scheduler."""
    scheduler.shutdown(wait=False)
    logger.info("⏹️ Scheduler stopped")