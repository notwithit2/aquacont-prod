"""Schedule service tests"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.models import Base, Aquarium, Schedule
from app.services.schedule_service import ScheduleService


@pytest.fixture
def db_session():
    """Create a test database session"""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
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
    session.commit()
    
    yield session
    session.close()


def test_create_schedule(db_session):
    """Test creating a schedule"""
    service = ScheduleService()
    
    schedule = service.create_schedule(
        db_session,
        aquarium_id=1,
        name="Morning Light",
        equipment_type="light",
        action="on",
        cron_expression="0 8 * * *"
    )
    
    assert schedule.id is not None
    assert schedule.name == "Morning Light"
    assert schedule.is_active == True


def test_get_all_schedules(db_session):
    """Test getting all schedules"""
    service = ScheduleService()
    
    # Create test schedules
    service.create_schedule(
        db_session, 1, "Schedule 1", "light", "on", "0 8 * * *"
    )
    service.create_schedule(
        db_session, 1, "Schedule 2", "heater", "off", "0 20 * * *"
    )
    
    schedules = service.get_all_schedules(db_session, 1)
    assert len(schedules) == 2


def test_toggle_schedule(db_session):
    """Test toggling schedule active state"""
    service = ScheduleService()
    
    schedule = service.create_schedule(
        db_session, 1, "Test Schedule", "light", "on", "0 8 * * *"
    )
    
    assert schedule.is_active == True
    
    # Toggle off
    toggled = service.toggle_schedule(db_session, schedule.id)
    assert toggled.is_active == False
    
    # Toggle back on
    toggled = service.toggle_schedule(db_session, schedule.id)
    assert toggled.is_active == True


def test_delete_schedule(db_session):
    """Test deleting a schedule"""
    service = ScheduleService()
    
    schedule = service.create_schedule(
        db_session, 1, "Test Schedule", "light", "on", "0 8 * * *"
    )
    
    schedule_id = schedule.id
    service.delete_schedule(db_session, schedule_id)
    
    # Verify it's deleted
    schedules = service.get_all_schedules(db_session, 1)
    assert len(schedules) == 0
