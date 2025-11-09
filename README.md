# AquaCont Production

Modern aquarium monitoring and control system for Raspberry Pi 4.

## Features

- **Real-time Monitoring**: Temperature, pH, dissolved oxygen, ORP, and water level
- **Equipment Control**: Automated control of pumps, heaters, lights, and feeders
- **Scheduling**: Flexible scheduling system for automated tasks
- **Modern UI**: Responsive web interface with dark/light theme support
- **AI Analytics**: Premium features for predictive maintenance and insights
- **License System**: Basic and Premium tiers

## Quick Start

### 1. Setup Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 4. Initialize Database

```bash
python -c "from app.core.database import init_db; init_db()"
```

### 5. Run Application

```bash
# Development
python main.py

# Production
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
```

### 6. Access Dashboard

Open your browser to `http://localhost:5000`

## Project Structure

```
aquacont-prod/
├── app/
│   ├── core/          # Core application logic
│   ├── api/           # API routes and endpoints
│   ├── hardware/      # Hardware interface
│   ├── ai/            # AI/ML modules
│   └── utils/         # Utility functions
├── static/            # Frontend assets
├── templates/         # HTML templates
├── tests/             # Test suite
├── main.py            # Application entry point
└── requirements.txt   # Python dependencies
```

## Hardware Setup

For Raspberry Pi deployment:

1. Enable GPIO and I2C interfaces
2. Connect sensors according to hardware documentation
3. Set `MOCK_HARDWARE=False` in `.env`
4. Uncomment hardware dependencies in `requirements.txt`

## API Documentation

Once running, visit:
- API docs: `http://localhost:5000/docs`
- Alternative docs: `http://localhost:5000/redoc`

## Testing

```bash
pytest
```

## License

See planning.md for license tier details.
