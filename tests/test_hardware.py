"""Hardware module tests"""
import pytest
from app.hardware.gpio_controller import GPIOController
from app.hardware.sensors import SensorManager


def test_gpio_controller_mock():
    """Test GPIO controller in mock mode"""
    gpio = GPIOController(mock_mode=True)
    
    # Setup pin
    gpio.setup_pin(17, "output")
    
    # Set pin state
    gpio.set_pin(17, True)
    assert gpio.get_pin(17) == True
    
    gpio.set_pin(17, False)
    assert gpio.get_pin(17) == False


def test_sensor_manager_mock():
    """Test sensor manager in mock mode"""
    sensors = SensorManager(mock_mode=True)
    
    # Test individual sensors
    temp = sensors.read_temperature()
    assert 20.0 <= temp <= 30.0
    
    ph = sensors.read_ph()
    assert 6.0 <= ph <= 8.0
    
    # Test read all
    data = sensors.read_all()
    assert "temperature" in data
    assert "ph" in data
    assert "oxygen" in data
    assert "timestamp" in data
