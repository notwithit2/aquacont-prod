"""License key validation and management"""
import hashlib
from datetime import datetime
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class LicenseManager:
    """Manages license key validation"""
    
    def __init__(self):
        self.current_license: Optional[str] = None
        self.license_type: str = "basic"
        logger.info("LicenseManager initialized")
    
    def validate_license(self, license_key: str) -> bool:
        """Validate a license key"""
        # TODO: Implement proper license validation
        # This is a placeholder implementation
        if not license_key:
            return False
        
        # Simple hash-based validation (replace with proper implementation)
        expected_hash = hashlib.sha256(b"premium_license").hexdigest()
        key_hash = hashlib.sha256(license_key.encode()).hexdigest()
        
        is_valid = key_hash == expected_hash
        
        if is_valid:
            self.current_license = license_key
            self.license_type = "premium"
            logger.info("Premium license activated")
        else:
            logger.warning("Invalid license key provided")
        
        return is_valid
    
    def is_premium(self) -> bool:
        """Check if premium features are available"""
        return self.license_type == "premium"
    
    def get_license_info(self) -> dict:
        """Get current license information"""
        return {
            "type": self.license_type,
            "is_active": self.current_license is not None,
            "features": self._get_available_features()
        }
    
    def _get_available_features(self) -> list:
        """Get list of available features based on license"""
        basic_features = [
            "sensor_monitoring",
            "equipment_control",
            "basic_scheduling"
        ]
        
        premium_features = [
            "ai_analytics",
            "predictive_maintenance",
            "advanced_reporting",
            "historical_data",
            "remote_access"
        ]
        
        if self.is_premium():
            return basic_features + premium_features
        
        return basic_features


# Global license manager instance
license_manager = LicenseManager()
