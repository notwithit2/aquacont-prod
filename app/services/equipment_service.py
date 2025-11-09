"""Equipment control service"""
import logging
from datetime import datetime
from typing import Dict, List, Optional
from sqlalchemy.orm import Session

from ..core.models import Equipment, EquipmentLog
from ..hardware.gpio_controller import gpio_controller

logger = logging.getLogger(__name__)


class EquipmentService:
    """Manages equipment control and state"""
    
    def __init__(self):
        self.gpio = gpio_controller
        logger.info("EquipmentService initialized")
    
    def control_equipment(
        self,
        db: Session,
        equipment_id: int,
        action: str,
        value: Optional[float] = None
    ) -> Dict[str, any]:
        """Control equipment (on/off/set value)"""
        equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
        
        if not equipment:
            raise ValueError(f"Equipment {equipment_id} not found")
        
        try:
            if action == "on":
                self._turn_on(equipment)
                equipment.is_active = True
            elif action == "off":
                self._turn_off(equipment)
                equipment.is_active = False
            elif action == "set_value":
                if value is None:
                    raise ValueError("Value required for set_value action")
                self._set_value(equipment, value)
            else:
                raise ValueError(f"Unknown action: {action}")
            
            # Log the action
            log = EquipmentLog(
                equipment_id=equipment_id,
                action=action,
                value=value,
                timestamp=datetime.utcnow()
            )
            db.add(log)
            db.commit()
            
            logger.info(f"Equipment {equipment_id} action {action} completed")
            
            return {
                "equipment_id": equipment_id,
                "action": action,
                "value": value,
                "status": "success",
                "is_active": equipment.is_active
            }
            
        except Exception as e:
            logger.error(f"Error controlling equipment {equipment_id}: {e}")
            db.rollback()
            raise
    
    def get_equipment_state(self, db: Session, equipment_id: int) -> Dict[str, any]:
        """Get current equipment state"""
        equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
        
        if not equipment:
            raise ValueError(f"Equipment {equipment_id} not found")
        
        return {
            "id": equipment.id,
            "name": equipment.name,
            "type": equipment.equipment_type,
            "is_active": equipment.is_active,
            "gpio_pin": equipment.gpio_pin,
            "power_watts": equipment.power_watts
        }
    
    def get_all_equipment(self, db: Session, aquarium_id: int) -> List[Equipment]:
        """Get all equipment for an aquarium"""
        return db.query(Equipment).filter(
            Equipment.aquarium_id == aquarium_id
        ).all()
    
    def get_equipment_logs(
        self,
        db: Session,
        equipment_id: int,
        limit: int = 50
    ) -> List[EquipmentLog]:
        """Get equipment action logs"""
        return db.query(EquipmentLog).filter(
            EquipmentLog.equipment_id == equipment_id
        ).order_by(EquipmentLog.timestamp.desc()).limit(limit).all()
    
    def _turn_on(self, equipment: Equipment):
        """Turn equipment on"""
        if equipment.gpio_pin:
            self.gpio.set_pin(equipment.gpio_pin, True)
        logger.info(f"Turned on {equipment.name}")
    
    def _turn_off(self, equipment: Equipment):
        """Turn equipment off"""
        if equipment.gpio_pin:
            self.gpio.set_pin(equipment.gpio_pin, False)
        logger.info(f"Turned off {equipment.name}")
    
    def _set_value(self, equipment: Equipment, value: float):
        """Set equipment value (e.g., PWM for lights)"""
        # TODO: Implement PWM control for variable equipment
        logger.info(f"Set {equipment.name} to {value}")


# Global equipment service instance
equipment_service = EquipmentService()
