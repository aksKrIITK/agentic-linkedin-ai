"""Scheduler service for background tasks."""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Callable, Optional
from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class SchedulerService:
    """Service for scheduling background tasks."""
    
    def __init__(self):
        """Initialize scheduler."""
        self.tasks: dict[str, asyncio.Task] = {}
        self.running = False
    
    async def start(self):
        """Start the scheduler."""
        self.running = True
        logger.info("Scheduler service started")
    
    async def stop(self):
        """Stop the scheduler."""
        self.running = False
        # Cancel all tasks
        for task in self.tasks.values():
            task.cancel()
        await asyncio.gather(*self.tasks.values(), return_exceptions=True)
        self.tasks.clear()
        logger.info("Scheduler service stopped")
    
    async def schedule_periodic(
        self,
        name: str,
        func: Callable,
        interval_seconds: int,
        delay_seconds: int = 0
    ):
        """Schedule a periodic task."""
        if name in self.tasks:
            logger.warning(f"Task {name} already scheduled, replacing...")
            self.tasks[name].cancel()
        
        async def periodic_task():
            if delay_seconds > 0:
                await asyncio.sleep(delay_seconds)
            
            while self.running:
                try:
                    await func()
                except Exception as e:
                    logger.error(f"Periodic task {name} failed: {e}")
                
                await asyncio.sleep(interval_seconds)
        
        self.tasks[name] = asyncio.create_task(periodic_task())
        logger.info(f"Scheduled periodic task: {name} (interval: {interval_seconds}s)")
    
    async def schedule_at(
        self,
        name: str,
        func: Callable,
        run_at: datetime
    ):
        """Schedule a task to run at a specific time."""
        if name in self.tasks:
            logger.warning(f"Task {name} already scheduled, replacing...")
            self.tasks[name].cancel()
        
        async def scheduled_task():
            now = datetime.utcnow()
            if run_at > now:
                delay = (run_at - now).total_seconds()
                await asyncio.sleep(delay)
            
            try:
                await func()
            except Exception as e:
                logger.error(f"Scheduled task {name} failed: {e}")
            finally:
                if name in self.tasks:
                    del self.tasks[name]
        
        self.tasks[name] = asyncio.create_task(scheduled_task())
        logger.info(f"Scheduled task: {name} (at: {run_at})")
    
    async def cancel_task(self, name: str):
        """Cancel a scheduled task."""
        if name in self.tasks:
            self.tasks[name].cancel()
            del self.tasks[name]
            logger.info(f"Cancelled task: {name}")


# Singleton instance
_scheduler_service: Optional[SchedulerService] = None


async def get_scheduler_service() -> SchedulerService:
    """Get scheduler service instance."""
    global _scheduler_service
    if _scheduler_service is None:
        _scheduler_service = SchedulerService()
        await _scheduler_service.start()
    return _scheduler_service
