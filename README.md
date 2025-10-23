# Medical Image Annotation System

An AI-driven web-based workflow system for medical image annotation that helps radiologists review and manage medical images faster.

## Features

- **FastAPI Backend**: RESTful API for medical image processing and annotation
- **React Frontend**: Modern web interface for radiologists to annotate and review images
- **AI Integration**: OpenAI and CLIP models for automatic report summarization and image matching
- **Background Processing**: Celery with Redis for efficient AI inference tasks
- **Data Lineage**: Neo4j-based tracking for full visibility of dataset versions
- **Docker Support**: Easy deployment and scaling

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend │    │   FastAPI Backend│    │   AI Services   │
│                 │◄──►│                 │◄──►│                 │
│ - Image Viewer   │    │ - REST API      │    │ - OpenAI GPT    │
│ - Annotation UI  │    │ - File Upload   │    │ - CLIP Model    │
│ - Report Review  │    │ - Auth System   │    │ - Summarization │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Background    │
                       │   Processing    │
                       │                 │
                       │ - Celery Tasks  │
                       │ - Redis Queue   │
                       │ - AI Inference  │
                       └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Data Storage  │
                       │                 │
                       │ - PostgreSQL    │
                       │ - Neo4j         │
                       │ - File Storage  │
                       └─────────────────┘
```

## Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd medical-image-annotation
   ```

2. **Start with Docker Compose**
   ```bash
   docker-compose up -d
   ```

3. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Development Setup

### Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend (React)
```bash
cd frontend
npm install
npm start
```

### Services
- Redis: `redis-server`
- Celery Worker: `celery -A app.celery worker --loglevel=info`
- Neo4j: Follow Neo4j installation guide

## API Endpoints

- `POST /api/images/upload` - Upload medical images
- `GET /api/images/{id}` - Retrieve image metadata
- `POST /api/annotations` - Create annotations
- `GET /api/reports/summarize` - Generate AI summaries
- `GET /api/lineage/trace` - Track data lineage

## Technologies Used

- **Backend**: FastAPI, Python 3.9+
- **Frontend**: React 18, TypeScript, Material-UI
- **AI/ML**: OpenAI API, CLIP, Transformers
- **Background Tasks**: Celery, Redis
- **Databases**: PostgreSQL, Neo4j
- **Deployment**: Docker, Docker Compose

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details
