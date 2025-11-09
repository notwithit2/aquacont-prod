"""Sensor data collection service"""
import logging
from datetime import datetime
from typing import Dict, List, Optional
from sqlalchemy.orm import Session

from ..core.models import SensorReading, Aquarium
from ..hardware.sensors import sensor_manager

logger = logging.getLogger(__name__)


class SensorService:
    """Manages sensor data collection and storage"""
    
    def __init__(self):
        self.sensor_manager = sensor_manager
        logger.info("SensorService initialized")
    
    def collect_sensor_data(self, aquarium_id: int, db: Session) -> Dict[str, float]:
        """Collect current sensor readings"""
        try:
            data = self.sensor_manager.read_all()
            
            # Store readings in database
            readings = {
                "temperature": data["temperature"],
                "ph": data["ph"],
                "oxygen": data["oxygen"],
                "orp": data["orp"],
                "water_level": data["water_level"]
            }
            
            for sensor_type, value in readings.items():
                reading = SensorReading(
                    aquarium_id=aquarium_id,
                    sensor_type=sensor_type,
                    value=value,
                    unit=self._get_unit(sensor_type),
                    timestamp=datetime.utcnow()
                )
                db.add(reading)
            
            db.commit()
            logger.info(f"Collected sensor data for aquarium {aquarium_id}")
            
            return readings
            
        except Exception as e:
            logger.error(f"Error collecting sensor data: {e}")
            db.rollback()
            raise
    
    def get_current_readings(self, aquarium_id: Optional[int] = None) -> Dict[str, float]:
        """Get current sensor readings without storing"""
        data = self.sensor_manager.read_all()
        return {
            "temperature": data["temperature"],
            "ph": data["ph"],
            "oxygen": data["oxygen"],
            "orp": data["orp"],
            "water_level": data["water_level"],
            "timestamp": data["timestamp"]
        }
    
    def get_historical_data(
        self,
        db: Session,
        aquarium_id: int,
        sensor_type: str,
        limit: int = 100
    ) -> List[SensorReading]:
        """Get historical sensor data"""
        readings = db.query(SensorReading).filter(
            SensorReading.aquarium_id == aquarium_id,
            SensorReading.sensor_type == sensor_type
        ).order_by(SensorReading.timestamp.desc()).limit(limit).all()
        
        return readings
    
    def get_sensor_stats(
        self,
        db: Session,
        aquarium_id: int,
        sensor_type: str
    ) -> Dict[str, float]:
        """Get statistical summary of sensor data"""
        from sqlalchemy import func
        
        stats = db.query(
            func.avg(SensorReading.value).label('avg'),
            func.min(SensorReading.value).label('min'),
            func.max(SensorReading.value).label('max'),
            func.count(SensorReading.id).label('count')
        ).filter(
            SensorReading.aquarium_id == aquarium_id,
            SensorReading.sensor_type == sensor_type
        ).first()
        
        return {
            "average": float(stats.avg) if stats.avg else 0,
            "minimum": float(stats.min) if stats.min else 0,
            "maximum": float(stats.max) if stats.max else 0,
            "count": int(stats.count) if stats.count else 0
        }
    
    def _get_unit(self, sensor_type: str) -> str:
        """Get unit for sensor type"""
        units = {
            "temperature": "celsius",
            "ph": "pH",
            "oxygen": "mg/L",
            "orp": "mV",
            "water_level": "percent"
        }
        return units.get(sensor_type, "unknown")


# Global sensor service instance
sensor_service = SensorService()
