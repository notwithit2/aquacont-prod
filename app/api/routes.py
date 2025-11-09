"""API route definitions"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from ..core.models import SensorReading, Equipment, Schedule, Alert
from ..core.database import get_db
from ..services.sensor_service import sensor_service
from ..services.equipment_service import equipment_service
from ..services.alert_service import alert_service
from ..services.schedule_service import schedule_service

router = APIRouter()


# Pydantic models for request/response
class EquipmentControlRequest(BaseModel):
    action: str
    value: Optional[float] = None


class ScheduleCreateRequest(BaseModel):
    aquarium_id: int
    name: str
    equipment_type: str
    action: str
    cron_expression: str


class AlertThresholdRequest(BaseModel):
    sensor_type: str
    min_value: float
    max_value: float


# Sensor endpoints
@router.get("/sensors/current")
async def get_current_sensors(aquarium_id: Optional[int] = Query(None)):
    """Get current sensor readings"""
    try:
        readings = sensor_service.get_current_readings(aquarium_id)
        return readings
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sensors/history/{sensor_type}")
async def get_sensor_history(
    sensor_type: str,
    aquarium_id: int = Query(1),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db)
):
    """Get historical sensor data"""
    try:
        readings = sensor_service.get_historical_data(db, aquarium_id, sensor_type, limit)
        return [
            {
                "value": r.value,
                "unit": r.unit,
                "timestamp": r.timestamp.isoformat()
            }
            for r in readings
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sensors/stats/{sensor_type}")
async def get_sensor_stats(
    sensor_type: str,
    aquarium_id: int = Query(1),
    db: Session = Depends(get_db)
):
    """Get statistical summary of sensor data"""
    try:
        stats = sensor_service.get_sensor_stats(db, aquarium_id, sensor_type)
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sensors/collect")
async def collect_sensor_data(
    aquarium_id: int = Query(1),
    db: Session = Depends(get_db)
):
    """Manually trigger sensor data collection"""
    try:
        readings = sensor_service.collect_sensor_data(aquarium_id, db)
        
        # Check thresholds and create alerts
        for sensor_type, value in readings.items():
            alert_service.check_sensor_thresholds(db, aquarium_id, sensor_type, value)
        
        return {"status": "success", "readings": readings}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Equipment endpoints
@router.get("/equipment")
async def get_equipment(
    aquarium_id: int = Query(1),
    db: Session = Depends(get_db)
):
    """Get all equipment"""
    try:
        equipment = equipment_service.get_all_equipment(db, aquarium_id)
        return [
            {
                "id": e.id,
                "name": e.name,
                "type": e.equipment_type,
                "is_active": e.is_active,
                "gpio_pin": e.gpio_pin,
                "power_watts": e.power_watts
            }
            for e in equipment
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/equipment/{equipment_id}")
async def get_equipment_detail(
    equipment_id: int,
    db: Session = Depends(get_db)
):
    """Get equipment details"""
    try:
        equipment = equipment_service.get_equipment_state(db, equipment_id)
        return equipment
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/equipment/{equipment_id}/control")
async def control_equipment_endpoint(
    equipment_id: int,
    request: EquipmentControlRequest,
    db: Session = Depends(get_db)
):
    """Control equipment (on/off/set value)"""
    try:
        result = equipment_service.control_equipment(
            db, equipment_id, request.action, request.value
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/equipment/{equipment_id}/logs")
async def get_equipment_logs(
    equipment_id: int,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db)
):
    """Get equipment action logs"""
    try:
        logs = equipment_service.get_equipment_logs(db, equipment_id, limit)
        return [
            {
                "action": log.action,
                "value": log.value,
                "timestamp": log.timestamp.isoformat()
            }
            for log in logs
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Schedule endpoints
@router.get("/schedules")
async def get_schedules(
    aquarium_id: int = Query(1),
    db: Session = Depends(get_db)
):
    """Get all schedules"""
    try:
        schedules = schedule_service.get_all_schedules(db, aquarium_id)
        return [
            {
                "id": s.id,
                "name": s.name,
                "equipment_type": s.equipment_type,
                "action": s.action,
                "cron_expression": s.cron_expression,
                "is_active": s.is_active,
                "created_at": s.created_at.isoformat()
            }
            for s in schedules
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/schedules")
async def create_schedule_endpoint(
    request: ScheduleCreateRequest,
    db: Session = Depends(get_db)
):
    """Create a new schedule"""
    try:
        schedule = schedule_service.create_schedule(
            db,
            request.aquarium_id,
            request.name,
            request.equipment_type,
            request.action,
            request.cron_expression
        )
        return {
            "id": schedule.id,
            "name": schedule.name,
            "status": "created"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/schedules/{schedule_id}/toggle")
async def toggle_schedule(
    schedule_id: int,
    db: Session = Depends(get_db)
):
    """Toggle schedule active state"""
    try:
        schedule = schedule_service.toggle_schedule(db, schedule_id)
        return {
            "id": schedule.id,
            "is_active": schedule.is_active
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/schedules/{schedule_id}")
async def delete_schedule(
    schedule_id: int,
    db: Session = Depends(get_db)
):
    """Delete a schedule"""
    try:
        schedule_service.delete_schedule(db, schedule_id)
        return {"status": "deleted"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Alert endpoints
@router.get("/alerts")
async def get_alerts(
    aquarium_id: int = Query(1),
    unread_only: bool = Query(False),
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db)
):
    """Get alerts"""
    try:
        if unread_only:
            alerts = alert_service.get_unread_alerts(db, aquarium_id)
        else:
            alerts = alert_service.get_all_alerts(db, aquarium_id, limit)
        
        return [
            {
                "id": a.id,
                "type": a.alert_type,
                "message": a.message,
                "is_read": a.is_read,
                "created_at": a.created_at.isoformat()
            }
            for a in alerts
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/alerts/{alert_id}/read")
async def mark_alert_read(
    alert_id: int,
    db: Session = Depends(get_db)
):
    """Mark alert as read"""
    try:
        alert = alert_service.mark_alert_read(db, alert_id)
        return {"id": alert.id, "is_read": alert.is_read}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/alerts/read-all")
async def mark_all_alerts_read(
    aquarium_id: int = Query(1),
    db: Session = Depends(get_db)
):
    """Mark all alerts as read"""
    try:
        count = alert_service.mark_all_read(db, aquarium_id)
        return {"count": count, "status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/alerts/thresholds")
async def get_alert_thresholds():
    """Get alert thresholds"""
    return alert_service.get_thresholds()


@router.put("/alerts/thresholds")
async def set_alert_threshold(request: AlertThresholdRequest):
    """Set alert threshold for a sensor"""
    try:
        alert_service.set_threshold(
            request.sensor_type,
            request.min_value,
            request.max_value
        )
        return {"status": "success", "sensor_type": request.sensor_type}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
