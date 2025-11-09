# AquaCont Quick Start Guide

## Prerequisites

- Python 3.13+ installed
- Git installed
- Windows/Linux/macOS

## Installation

### 1. Clone or Navigate to Project
```bash
cd C:\Users\ntowithit\Documents\aquacont-prod
```

### 2. Activate Virtual Environment

**Windows:**
```bash
.\venv\Scripts\activate
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

### 3. Verify Installation
```bash
python -c "from app.core.database import init_db; init_db(); print('✓ Database OK')"
```

## Running the Application

### Development Mode
```bash
python main.py
```

The application will start on `http://localhost:8000`

### Production Mode
```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
```

## Testing

### Run All Tests
```bash
pytest tests/ -v
```

### Run Specific Test File
```bash
pytest tests/test_api.py -v
pytest tests/test_hardware.py -v
```

## API Endpoints

Once running, access:

- **Root**: http://localhost:8000/
- **Health Check**: http://localhost:8000/health
- **API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

### Example API Calls

**Get Current Sensor Data:**
```bash
curl http://localhost:8000/api/v1/sensors/current
```

**Get Equipment List:**
```bash
curl http://localhost:8000/api/v1/equipment
```

## Configuration

### Environment Variables

Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
```

Key settings:
- `DEBUG=True` - Enable debug mode
- `MOCK_HARDWARE=True` - Use mock hardware (no Raspberry Pi needed)
- `DATABASE_URL=sqlite:///./aquacont.db` - Database connection
- `SECRET_KEY=...` - Change for production!

## Project Structure

```
aquacont-prod/
├── app/
│   ├── core/          # Configuration, models, database
│   ├── api/           # API routes and authentication
│   ├── hardware/      # GPIO and sensor interfaces
│   ├── ai/            # AI/ML analytics (premium)
│   └── utils/         # Utilities and license manager
├── tests/             # Test suite
├── main.py            # Application entry point
└── requirements.txt   # Dependencies
```

## Development Workflow

### 1. Make Changes
Edit files in the `app/` directory

### 2. Run Tests
```bash
pytest tests/ -v
```

### 3. Run Application
```bash
python main.py
```

### 4. Check API Docs
Visit http://localhost:8000/docs

### 5. Commit Changes
```bash
git add .
git commit -m "Description of changes"
```

## Common Tasks

### Initialize Database
```bash
python -c "from app.core.database import init_db; init_db()"
```

### Check Configuration
```bash
python -c "from app.core.config import settings; print(settings.model_dump())"
```

### Test Hardware (Mock Mode)
```bash
python -c "from app.hardware.sensors import sensor_manager; print(sensor_manager.read_all())"
```

## Troubleshooting

### Import Errors
Ensure virtual environment is activated:
```bash
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/macOS
```

### Database Errors
Reinitialize database:
```bash
rm aquacont.db  # Delete existing database
python -c "from app.core.database import init_db; init_db()"
```

### Port Already in Use
Change port in `main.py` or kill existing process:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /F /PID <PID>

# Linux/macOS
lsof -ti:8000 | xargs kill -9
```

## Next Steps

- **Phase 2**: Implement hardware interface and complete API endpoints
- **Phase 3**: Build modern web interface with React/Vue
- **Phase 4**: Add comprehensive testing
- **Phase 5**: Implement AI features
- **Phase 6**: Deploy to production

See `tasks.md` for detailed roadmap.

## Support

- Check `README.md` for detailed documentation
- See `PHASE1_SUMMARY.md` for Phase 1 completion details
- Review `planning.md` for architecture overview
- Check `modules.md` for dependency information
