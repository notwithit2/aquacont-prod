"""Task scheduling using APScheduler"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime


class SchedulerService:
    """Manages scheduled tasks for equipment automation"""
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        
    def start(self):
        """Start the scheduler"""
        if not self.scheduler.running:
            self.scheduler.start()
            
    def stop(self):
        """Stop the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            
    def add_job(self, func, trigger, job_id: str, **kwargs):
        """Add a scheduled job"""
        self.scheduler.add_job(func, trigger, id=job_id, **kwargs)
        
    def remove_job(self, job_id: str):
        """Remove a scheduled job"""
        if self.scheduler.get_job(job_id):
            self.scheduler.remove_job(job_id)
            
    def add_cron_job(self, func, cron_expression: str, job_id: str):
        """Add a cron-based scheduled job"""
        trigger = CronTrigger.from_crontab(cron_expression)
        self.add_job(func, trigger, job_id)


# Global scheduler instance
scheduler_service = SchedulerService()
