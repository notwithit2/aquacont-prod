"""GPIO control for Raspberry Pi hardware"""
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class GPIOController:
    """Manages GPIO pins for equipment control"""
    
    def __init__(self, mock_mode: bool = True):
        self.mock_mode = mock_mode
        self.pin_states: Dict[int, bool] = {}
        
        if not mock_mode:
            try:
                import RPi.GPIO as GPIO
                self.GPIO = GPIO
                self.GPIO.setmode(GPIO.BCM)
                logger.info("GPIO initialized in hardware mode")
            except ImportError:
                logger.warning("RPi.GPIO not available, falling back to mock mode")
                self.mock_mode = True
        else:
            logger.info("GPIO initialized in mock mode")
    
    def setup_pin(self, pin: int, mode: str = "output"):
        """Setup a GPIO pin"""
        if self.mock_mode:
            logger.info(f"Mock: Setup pin {pin} as {mode}")
            self.pin_states[pin] = False
        else:
            pin_mode = self.GPIO.OUT if mode == "output" else self.GPIO.IN
            self.GPIO.setup(pin, pin_mode)
            logger.info(f"Setup pin {pin} as {mode}")
    
    def set_pin(self, pin: int, state: bool):
        """Set a GPIO pin state"""
        if self.mock_mode:
            logger.info(f"Mock: Set pin {pin} to {state}")
            self.pin_states[pin] = state
        else:
            self.GPIO.output(pin, self.GPIO.HIGH if state else self.GPIO.LOW)
            logger.info(f"Set pin {pin} to {state}")
    
    def get_pin(self, pin: int) -> bool:
        """Get a GPIO pin state"""
        if self.mock_mode:
            return self.pin_states.get(pin, False)
        else:
            return bool(self.GPIO.input(pin))
    
    def cleanup(self):
        """Cleanup GPIO resources"""
        if not self.mock_mode:
            self.GPIO.cleanup()
            logger.info("GPIO cleanup completed")


# Global GPIO controller instance
gpio_controller = GPIOController(mock_mode=True)
