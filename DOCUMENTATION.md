# Medical Image Annotation System

An AI-driven web-based workflow system for medical image annotation that helps radiologists review and manage medical images faster.

## 🚀 Features

- **FastAPI Backend**: RESTful API for medical image processing and annotation
- **React Frontend**: Modern web interface for radiologists to annotate and review images
- **AI Integration**: OpenAI and CLIP models for automatic report summarization and image matching
- **Background Processing**: Celery with Redis for efficient AI inference tasks
- **Data Lineage**: Neo4j-based tracking for full visibility of dataset versions
- **Docker Support**: Easy deployment and scaling

## 🏗️ Architecture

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

## 🛠️ Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **PostgreSQL**: Primary database for application data
- **Redis**: Message broker for Celery tasks
- **Neo4j**: Graph database for data lineage tracking
- **Celery**: Distributed task queue for background processing
- **OpenAI API**: AI-powered report summarization
- **CLIP**: Vision-language model for image-text matching
- **SQLAlchemy**: ORM for database operations
- **Alembic**: Database migrations

### Frontend
- **React 18**: Modern JavaScript framework
- **TypeScript**: Type-safe JavaScript
- **Material-UI**: React component library
- **Axios**: HTTP client for API calls
- **React Router**: Client-side routing

### DevOps
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **Git**: Version control

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd medical-image-annotation
   ```

2. **Configure environment**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

3. **Start the system**
   
   **On Linux/macOS:**
   ```bash
   ./start.sh
   ```
   
   **On Windows:**
   ```cmd
   start.bat
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Neo4j Browser: http://localhost:7474

## 📋 Configuration

### Environment Variables

Create a `.env` file based on `env.example`:

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/medical_annotation
REDIS_URL=redis://localhost:6379

# Neo4j Configuration
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Application Configuration
SECRET_KEY=your_secret_key_here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# File Storage
UPLOAD_DIR=./data/uploads
MAX_FILE_SIZE=100MB

# AI Model Configuration
CLIP_MODEL_NAME=openai/clip-vit-base-patch32
MAX_IMAGE_SIZE=1024
BATCH_SIZE=32
```

### Required API Keys

1. **OpenAI API Key**: Get from https://platform.openai.com/api-keys
   - Used for report summarization and analysis
   - Required for AI features

2. **Optional**: Other AI service keys can be added for enhanced functionality

## 🔧 Development Setup

### Backend Development

1. **Install Python dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Set up database**
   ```bash
   # Run migrations
   alembic upgrade head
   ```

3. **Start development server**
   ```bash
   uvicorn app.main:app --reload
   ```

4. **Start Celery worker**
   ```bash
   celery -A app.celery worker --loglevel=info
   ```

### Frontend Development

1. **Install Node.js dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Start development server**
   ```bash
   npm start
   ```

### Services Setup

1. **PostgreSQL**
   ```bash
   # Using Docker
   docker run -d --name postgres \
     -e POSTGRES_DB=medical_annotation \
     -e POSTGRES_USER=postgres \
     -e POSTGRES_PASSWORD=postgres \
     -p 5432:5432 postgres:15
   ```

2. **Redis**
   ```bash
   # Using Docker
   docker run -d --name redis -p 6379:6379 redis:7-alpine
   ```

3. **Neo4j**
   ```bash
   # Using Docker
   docker run -d --name neo4j \
     -e NEO4J_AUTH=neo4j/password \
     -p 7474:7474 -p 7687:7687 neo4j:5.0
   ```

## 📚 API Documentation

### Authentication Endpoints
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user info

### Image Management
- `POST /api/images/upload` - Upload medical images
- `GET /api/images/` - List images with filtering
- `GET /api/images/{id}` - Get image details
- `GET /api/images/{id}/file` - Get image file
- `POST /api/images/{id}/similar` - Find similar images

### Annotation Management
- `POST /api/annotations` - Create annotation
- `GET /api/annotations/` - List annotations
- `GET /api/annotations/{id}` - Get annotation details
- `PUT /api/annotations/{id}` - Update annotation
- `DELETE /api/annotations/{id}` - Delete annotation

### Report Generation
- `POST /api/reports/` - Create radiology report
- `GET /api/reports/` - List reports
- `POST /api/reports/summarize` - Generate AI summary
- `POST /api/reports/match-image` - Match image with findings

### Data Lineage
- `POST /api/lineage/datasets` - Create dataset version
- `GET /api/lineage/datasets` - List dataset versions
- `GET /api/lineage/trace/{type}/{id}` - Trace data lineage
- `GET /api/lineage/statistics/overview` - Get lineage statistics

## 🔍 Usage Examples

### Upload and Process Medical Images

1. **Upload an image**
   ```bash
   curl -X POST "http://localhost:8000/api/images/upload" \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -F "file=@medical_image.jpg" \
     -F "modality=CT" \
     -F "body_part=Chest"
   ```

2. **Get AI analysis**
   ```bash
   curl -X GET "http://localhost:8000/api/images/1" \
     -H "Authorization: Bearer YOUR_TOKEN"
   ```

### Generate Radiology Reports

1. **Create a report**
   ```bash
   curl -X POST "http://localhost:8000/api/reports/" \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{
       "image_id": 1,
       "original_text": "Chest X-ray shows clear lung fields..."
     }'
   ```

2. **Get AI summary**
   ```bash
   curl -X POST "http://localhost:8000/api/reports/summarize" \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -F "image_id=1" \
     -F "report_text=Chest X-ray shows clear lung fields..."
   ```

### Track Data Lineage

1. **Create dataset version**
   ```bash
   curl -X POST "http://localhost:8000/api/lineage/datasets" \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "chest_ct_dataset",
       "description": "Chest CT images for lung analysis",
       "image_ids": [1, 2, 3]
     }'
   ```

2. **Trace lineage**
   ```bash
   curl -X GET "http://localhost:8000/api/lineage/trace/Image/1" \
     -H "Authorization: Bearer YOUR_TOKEN"
   ```

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/
```

### Frontend Tests
```bash
cd frontend
npm test
```

### Integration Tests
```bash
# Run full system tests
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

## 📊 Monitoring and Logs

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f celery
```

### Health Checks
- Backend: http://localhost:8000/health
- Frontend: http://localhost:3000
- Neo4j: http://localhost:7474

### Metrics
- Celery monitoring: http://localhost:5555 (if Flower is enabled)
- Database metrics: Available through PostgreSQL admin tools

## 🚀 Deployment

### Production Deployment

1. **Update environment variables**
   ```bash
   # Set production values
   DEBUG=False
   SECRET_KEY=your_production_secret_key
   DATABASE_URL=postgresql://user:pass@prod_host:5432/medical_annotation
   ```

2. **Build and deploy**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

3. **Run migrations**
   ```bash
   docker-compose exec backend alembic upgrade head
   ```

### Scaling

- **Horizontal scaling**: Add more Celery workers
- **Database scaling**: Use read replicas for PostgreSQL
- **File storage**: Use cloud storage (S3, GCS) for images

## 🔒 Security Considerations

- **Authentication**: JWT tokens with expiration
- **File uploads**: File type validation and size limits
- **API security**: Rate limiting and CORS configuration
- **Data privacy**: Patient data anonymization
- **HTTPS**: Use SSL certificates in production

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 for Python code
- Use TypeScript for React components
- Write tests for new features
- Update documentation for API changes
- Use conventional commit messages

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Common Issues

1. **Docker not starting**
   - Ensure Docker Desktop is running
   - Check available disk space

2. **Database connection errors**
   - Verify PostgreSQL is running
   - Check connection string in .env

3. **AI features not working**
   - Verify OpenAI API key is set
   - Check API key has sufficient credits

4. **Neo4j connection issues**
   - Ensure Neo4j is accessible on port 7474
   - Check authentication credentials

### Getting Help

- Create an issue on GitHub
- Check the documentation
- Review the API docs at `/docs`

## 🗺️ Roadmap

### Planned Features
- [ ] Advanced annotation tools (polygons, 3D)
- [ ] Multi-user collaboration
- [ ] Model training pipeline
- [ ] Advanced analytics dashboard
- [ ] Mobile app support
- [ ] Integration with PACS systems
- [ ] Automated quality assurance
- [ ] Export to DICOM format

### Performance Improvements
- [ ] Image caching and CDN
- [ ] Database query optimization
- [ ] Async processing improvements
- [ ] Memory usage optimization

---

**Built with ❤️ for the medical imaging community**
