"""Schedule management service"""
import logging
from datetime import datetime
from typing import Dict, List, Optional
from sqlalchemy.orm import Session

from ..core.models import Schedule
from ..core.scheduler import scheduler_service
from .equipment_service import equipment_service

logger = logging.getLogger(__name__)


class ScheduleService:
    """Manages automated schedules"""
    
    def __init__(self):
        self.scheduler = scheduler_service
        logger.info("ScheduleService initialized")
    
    def create_schedule(
        self,
        db: Session,
        aquarium_id: int,
        name: str,
        equipment_type: str,
        action: str,
        cron_expression: str
    ) -> Schedule:
        """Create a new schedule"""
        schedule = Schedule(
            aquarium_id=aquarium_id,
            name=name,
            equipment_type=equipment_type,
            action=action,
            cron_expression=cron_expression,
            is_active=True,
            created_at=datetime.utcnow()
        )
        
        db.add(schedule)
        db.commit()
        db.refresh(schedule)
        
        # Add to scheduler
        if schedule.is_active:
            self._add_to_scheduler(db, schedule)
        
        logger.info(f"Created schedule: {name}")
        return schedule
    
    def update_schedule(
        self,
        db: Session,
        schedule_id: int,
        **kwargs
    ) -> Schedule:
        """Update an existing schedule"""
        schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
        
        if not schedule:
            raise ValueError(f"Schedule {schedule_id} not found")
        
        # Remove from scheduler
        self._remove_from_scheduler(schedule)
        
        # Update fields
        for key, value in kwargs.items():
            if hasattr(schedule, key):
                setattr(schedule, key, value)
        
        db.commit()
        
        # Re-add to scheduler if active
        if schedule.is_active:
            self._add_to_scheduler(db, schedule)
        
        logger.info(f"Updated schedule {schedule_id}")
        return schedule
    
    def delete_schedule(self, db: Session, schedule_id: int):
        """Delete a schedule"""
        schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
        
        if not schedule:
            raise ValueError(f"Schedule {schedule_id} not found")
        
        # Remove from scheduler
        self._remove_from_scheduler(schedule)
        
        db.delete(schedule)
        db.commit()
        
        logger.info(f"Deleted schedule {schedule_id}")
    
    def get_schedule(self, db: Session, schedule_id: int) -> Schedule:
        """Get a schedule by ID"""
        schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
        
        if not schedule:
            raise ValueError(f"Schedule {schedule_id} not found")
        
        return schedule
    
    def get_all_schedules(self, db: Session, aquarium_id: int) -> List[Schedule]:
        """Get all schedules for an aquarium"""
        return db.query(Schedule).filter(
            Schedule.aquarium_id == aquarium_id
        ).all()
    
    def toggle_schedule(self, db: Session, schedule_id: int) -> Schedule:
        """Toggle schedule active state"""
        schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
        
        if not schedule:
            raise ValueError(f"Schedule {schedule_id} not found")
        
        schedule.is_active = not schedule.is_active
        
        if schedule.is_active:
            self._add_to_scheduler(db, schedule)
        else:
            self._remove_from_scheduler(schedule)
        
        db.commit()
        
        logger.info(f"Toggled schedule {schedule_id} to {schedule.is_active}")
        return schedule
    
    def _add_to_scheduler(self, db: Session, schedule: Schedule):
        """Add schedule to APScheduler"""
        job_id = f"schedule_{schedule.id}"
        
        def execute_schedule():
            """Execute scheduled action"""
            logger.info(f"Executing schedule: {schedule.name}")
            # TODO: Implement equipment control based on schedule
            # equipment_service.control_equipment(db, equipment_id, schedule.action)
        
        try:
            self.scheduler.add_cron_job(
                execute_schedule,
                schedule.cron_expression,
                job_id
            )
            logger.info(f"Added schedule {schedule.id} to scheduler")
        except Exception as e:
            logger.error(f"Error adding schedule to scheduler: {e}")
    
    def _remove_from_scheduler(self, schedule: Schedule):
        """Remove schedule from APScheduler"""
        job_id = f"schedule_{schedule.id}"
        try:
            self.scheduler.remove_job(job_id)
            logger.info(f"Removed schedule {schedule.id} from scheduler")
        except Exception as e:
            logger.debug(f"Schedule {schedule.id} not in scheduler: {e}")


# Global schedule service instance
schedule_service = ScheduleService()
