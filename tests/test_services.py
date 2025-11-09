"""Service layer tests"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.models import Base, Aquarium, Equipment, SensorReading
from app.services.sensor_service import SensorService
from app.services.equipment_service import EquipmentService
from app.services.alert_service import AlertService


# Test database setup
@pytest.fixture
def db_session():
    """Create a test database session"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    # Create test aquarium
    aquarium = Aquarium(
        id=1,
        name="Test Aquarium",
        volume_liters=100,
        owner_id=1
    )
    session.add(aquarium)
    
    # Create test equipment
    equipment = Equipment(
        id=1,
        aquarium_id=1,
        name="Test Heater",
        equipment_type="heater",
        gpio_pin=17,
        is_active=False
    )
    session.add(equipment)
    session.commit()
    
    yield session
    session.close()


def test_sensor_service_get_current_readings():
    """Test getting current sensor readings"""
    service = SensorService()
    readings = service.get_current_readings()
    
    assert "temperature" in readings
    assert "ph" in readings
    assert "oxygen" in readings
    assert "timestamp" in readings
    assert isinstance(readings["temperature"], float)


def test_sensor_service_collect_data(db_session):
    """Test collecting and storing sensor data"""
    service = SensorService()
    readings = service.collect_sensor_data(1, db_session)
    
    assert "temperature" in readings
    
    # Verify data was stored
    stored = db_session.query(SensorReading).filter(
        SensorReading.aquarium_id == 1
    ).all()
    
    assert len(stored) == 5  # 5 sensor types


def test_equipment_service_control(db_session):
    """Test equipment control"""
    service = EquipmentService()
    
    # Turn on equipment
    result = service.control_equipment(db_session, 1, "on")
    assert result["status"] == "success"
    assert result["is_active"] == True
    
    # Turn off equipment
    result = service.control_equipment(db_session, 1, "off")
    assert result["status"] == "success"
    assert result["is_active"] == False


def test_equipment_service_get_state(db_session):
    """Test getting equipment state"""
    service = EquipmentService()
    state = service.get_equipment_state(db_session, 1)
    
    assert state["id"] == 1
    assert state["name"] == "Test Heater"
    assert state["type"] == "heater"


def test_alert_service_thresholds(db_session):
    """Test alert threshold checking"""
    service = AlertService()
    
    # Test value within threshold (no alert)
    alert = service.check_sensor_thresholds(db_session, 1, "temperature", 25.0)
    assert alert is None
    
    # Test value below threshold (alert)
    alert = service.check_sensor_thresholds(db_session, 1, "temperature", 20.0)
    assert alert is not None
    assert "too low" in alert.message


def test_alert_service_get_thresholds():
    """Test getting alert thresholds"""
    service = AlertService()
    thresholds = service.get_thresholds()
    
    assert "temperature" in thresholds
    assert "min" in thresholds["temperature"]
    assert "max" in thresholds["temperature"]


def test_alert_service_set_threshold():
    """Test setting alert threshold"""
    service = AlertService()
    service.set_threshold("temperature", 20.0, 30.0)
    
    thresholds = service.get_thresholds()
    assert thresholds["temperature"]["min"] == 20.0
    assert thresholds["temperature"]["max"] == 30.0
