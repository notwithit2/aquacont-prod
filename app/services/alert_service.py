"""Alert and notification service"""
import logging
from datetime import datetime
from typing import Dict, List, Optional
from sqlalchemy.orm import Session

from ..core.models import Alert, SensorReading

logger = logging.getLogger(__name__)


class AlertService:
    """Manages alerts and notifications"""
    
    def __init__(self):
        self.alert_thresholds = {
            "temperature": {"min": 22.0, "max": 28.0},
            "ph": {"min": 6.5, "max": 8.0},
            "oxygen": {"min": 6.0, "max": 12.0},
            "orp": {"min": 300, "max": 400},
            "water_level": {"min": 70, "max": 100}
        }
        logger.info("AlertService initialized")
    
    def check_sensor_thresholds(
        self,
        db: Session,
        aquarium_id: int,
        sensor_type: str,
        value: float
    ) -> Optional[Alert]:
        """Check if sensor value exceeds thresholds"""
        thresholds = self.alert_thresholds.get(sensor_type)
        
        if not thresholds:
            return None
        
        alert_message = None
        alert_type = "warning"
        
        if value < thresholds["min"]:
            alert_message = f"{sensor_type.title()} too low: {value}"
            alert_type = "error"
        elif value > thresholds["max"]:
            alert_message = f"{sensor_type.title()} too high: {value}"
            alert_type = "error"
        
        if alert_message:
            alert = Alert(
                aquarium_id=aquarium_id,
                alert_type=alert_type,
                message=alert_message,
                is_read=False,
                created_at=datetime.utcnow()
            )
            db.add(alert)
            db.commit()
            
            logger.warning(f"Alert created: {alert_message}")
            return alert
        
        return None
    
    def create_alert(
        self,
        db: Session,
        aquarium_id: int,
        alert_type: str,
        message: str
    ) -> Alert:
        """Create a new alert"""
        alert = Alert(
            aquarium_id=aquarium_id,
            alert_type=alert_type,
            message=message,
            is_read=False,
            created_at=datetime.utcnow()
        )
        db.add(alert)
        db.commit()
        
        logger.info(f"Alert created: {message}")
        return alert
    
    def get_unread_alerts(self, db: Session, aquarium_id: int) -> List[Alert]:
        """Get unread alerts for an aquarium"""
        return db.query(Alert).filter(
            Alert.aquarium_id == aquarium_id,
            Alert.is_read == False
        ).order_by(Alert.created_at.desc()).all()
    
    def get_all_alerts(
        self,
        db: Session,
        aquarium_id: int,
        limit: int = 50
    ) -> List[Alert]:
        """Get all alerts for an aquarium"""
        return db.query(Alert).filter(
            Alert.aquarium_id == aquarium_id
        ).order_by(Alert.created_at.desc()).limit(limit).all()
    
    def mark_alert_read(self, db: Session, alert_id: int) -> Alert:
        """Mark an alert as read"""
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        
        if not alert:
            raise ValueError(f"Alert {alert_id} not found")
        
        alert.is_read = True
        db.commit()
        
        logger.info(f"Alert {alert_id} marked as read")
        return alert
    
    def mark_all_read(self, db: Session, aquarium_id: int) -> int:
        """Mark all alerts as read for an aquarium"""
        count = db.query(Alert).filter(
            Alert.aquarium_id == aquarium_id,
            Alert.is_read == False
        ).update({"is_read": True})
        
        db.commit()
        logger.info(f"Marked {count} alerts as read")
        return count
    
    def set_threshold(self, sensor_type: str, min_value: float, max_value: float):
        """Update alert threshold for a sensor type"""
        self.alert_thresholds[sensor_type] = {
            "min": min_value,
            "max": max_value
        }
        logger.info(f"Updated threshold for {sensor_type}: {min_value}-{max_value}")
    
    def get_thresholds(self) -> Dict[str, Dict[str, float]]:
        """Get all alert thresholds"""
        return self.alert_thresholds.copy()


# Global alert service instance
alert_service = AlertService()
