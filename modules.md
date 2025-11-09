# Modules Used in AquaCont Production

## Python Modules

### Web Framework & API
- **fastapi** (Python) - Modern, fast web framework for building APIs with automatic OpenAPI documentation
- **uvicorn** (Python) - ASGI server for running FastAPI applications
- **python-multipart** (Python) - Required for form data and file uploads in FastAPI

### Database & ORM
- **sqlalchemy** (Python) - SQL toolkit and ORM for database operations
- **alembic** (Python) - Database migration tool for SQLAlchemy

### Authentication & Security
- **python-jose** (Python) - JWT token creation and validation
- **passlib** (Python) - Password hashing library with bcrypt support
- **bcrypt** (Python) - Modern password hashing algorithm

### Configuration Management
- **pydantic** (Python) - Data validation using Python type annotations
- **pydantic-settings** (Python) - Settings management with environment variables
- **python-dotenv** (Python) - Load environment variables from .env files

### Task Scheduling
- **apscheduler** (Python) - Advanced Python scheduler for cron-like tasks

### Hardware Interface (Raspberry Pi)
- **RPi.GPIO** (Python) - GPIO control for Raspberry Pi (commented out for development)
- **adafruit-circuitpython-pca9685** (Python) - PWM controller library (commented out)
- **w1thermsensor** (Python) - DS18B20 temperature sensor library (commented out)

### Data Processing
- **pandas** (Python) - Data manipulation and analysis
- **numpy** (Python) - Numerical computing library

### AI/ML (Premium Features)
- **scikit-learn** (Python) - Machine learning library for analytics and predictions

### Utilities
- **requests** (Python) - HTTP library for API calls
- **aiofiles** (Python) - Async file operations

### Production Server
- **gunicorn** (Python) - WSGI HTTP server for production deployment

### Development & Testing
- **pytest** (Python) - Testing framework
- **pytest-asyncio** (Python) - Async support for pytest
- **black** (Python) - Code formatter
- **flake8** (Python) - Code linter

## Module Purpose Summary

### Core Application
- FastAPI provides the web framework and API layer
- SQLAlchemy handles database operations with ORM
- Pydantic validates data and manages configuration

### Security
- JWT tokens for authentication
- Bcrypt for password hashing
- Environment-based configuration

### Hardware Control
- GPIO libraries for Raspberry Pi hardware control
- Mock mode for development without physical hardware

### Scheduling & Automation
- APScheduler for cron-based task scheduling
- Async support for non-blocking operations

### Data & Analytics
- Pandas/NumPy for data processing
- Scikit-learn for AI/ML features (premium tier)

### Production Deployment
- Gunicorn as production WSGI server
- Uvicorn as ASGI server
- Database migrations with Alembic

## Phase 2 Additions

### Service Layer (New in Phase 2)
- **sensor_service.py** - Sensor data collection, storage, and statistics
- **equipment_service.py** - Equipment control and state management
- **alert_service.py** - Alert generation and threshold monitoring
- **schedule_service.py** - Automated scheduling with APScheduler integration

### Enhanced API Layer
- Complete CRUD operations for all entities
- Pydantic models for request/response validation
- Integrated with service layer for business logic
- Comprehensive error handling

## Notes
- Hardware-specific modules (RPi.GPIO, etc.) are commented out in requirements.txt for development
- Uncomment hardware modules when deploying to Raspberry Pi
- All modules are production-ready and actively maintained
- No duplicate functionality across modules
- Service layer provides clean separation between API and business logic
