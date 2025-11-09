"""Database models using SQLAlchemy ORM"""
from datetime import datetime
from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    """User model for authentication"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Email verification
    email_verified = Column(Boolean, default=False)
    email_verified_at = Column(DateTime, nullable=True)
    
    # Two-Factor Authentication
    twofa_enabled = Column(Boolean, default=False)
    twofa_secret = Column(String(32), nullable=True)
    backup_codes = Column(Text, nullable=True)  # JSON string of backup codes
    
    # Relationships
    aquariums = relationship("Aquarium", back_populates="owner")


class Aquarium(Base):
    """Aquarium configuration and metadata"""
    __tablename__ = "aquariums"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    volume_liters = Column(Float)
    owner_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="aquariums")
    sensor_readings = relationship("SensorReading", back_populates="aquarium")
    equipment = relationship("Equipment", back_populates="aquarium")
    schedules = relationship("Schedule", back_populates="aquarium")


class SensorReading(Base):
    """Sensor data readings"""
    __tablename__ = "sensor_readings"
    
    id = Column(Integer, primary_key=True, index=True)
    aquarium_id = Column(Integer, ForeignKey("aquariums.id"))
    sensor_type = Column(String(50), nullable=False)  # temperature, ph, oxygen, orp, water_level
    value = Column(Float, nullable=False)
    unit = Column(String(20))
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    aquarium = relationship("Aquarium", back_populates="sensor_readings")


class Equipment(Base):
    """Equipment/device configuration"""
    __tablename__ = "equipment"
    
    id = Column(Integer, primary_key=True, index=True)
    aquarium_id = Column(Integer, ForeignKey("aquariums.id"))
    name = Column(String(100), nullable=False)
    equipment_type = Column(String(50), nullable=False)  # heater, filter, light, pump, feeder
    gpio_pin = Column(Integer)
    is_active = Column(Boolean, default=False)
    power_watts = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    aquarium = relationship("Aquarium", back_populates="equipment")
    logs = relationship("EquipmentLog", back_populates="equipment")


class EquipmentLog(Base):
    """Equipment state change logs"""
    __tablename__ = "equipment_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"))
    action = Column(String(50), nullable=False)  # on, off, set_value
    value = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    equipment = relationship("Equipment", back_populates="logs")


class Schedule(Base):
    """Automated schedules for equipment"""
    __tablename__ = "schedules"
    
    id = Column(Integer, primary_key=True, index=True)
    aquarium_id = Column(Integer, ForeignKey("aquariums.id"))
    name = Column(String(100), nullable=False)
    equipment_type = Column(String(50), nullable=False)
    action = Column(String(50), nullable=False)
    cron_expression = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    aquarium = relationship("Aquarium", back_populates="schedules")


class Alert(Base):
    """System alerts and notifications"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    aquarium_id = Column(Integer, ForeignKey("aquariums.id"))
    alert_type = Column(String(50), nullable=False)  # warning, error, info
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


class License(Base):
    """License key management"""
    __tablename__ = "licenses"
    
    id = Column(Integer, primary_key=True, index=True)
    license_key = Column(String(255), unique=True, nullable=False)
    license_type = Column(String(50), nullable=False)  # basic, premium
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
