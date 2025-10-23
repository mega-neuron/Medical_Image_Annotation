@echo off
REM Medical Image Annotation System Startup Script for Windows

echo Starting Medical Image Annotation System...

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Docker is not running. Please start Docker and try again.
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist .env (
    echo Creating .env file from template...
    copy env.example .env
    echo Please edit .env file with your configuration before running again.
    pause
    exit /b 1
)

REM Create data directories
echo Creating data directories...
if not exist data\uploads mkdir data\uploads
if not exist data\models mkdir data\models
if not exist data\datasets mkdir data\datasets

REM Start services with Docker Compose
echo Starting services with Docker Compose...
docker-compose up -d

REM Wait for services to be ready
echo Waiting for services to start...
timeout /t 10 /nobreak >nul

REM Check service health
echo Checking service health...

REM Check PostgreSQL
docker-compose exec -T postgres pg_isready -U postgres >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ PostgreSQL is ready
) else (
    echo ✗ PostgreSQL is not ready
)

REM Check Redis
docker-compose exec -T redis redis-cli ping >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Redis is ready
) else (
    echo ✗ Redis is not ready
)

REM Check Neo4j
curl -s http://localhost:7474 >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Neo4j is ready
) else (
    echo ✗ Neo4j is not ready
)

REM Check Backend
curl -s http://localhost:8000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Backend API is ready
) else (
    echo ✗ Backend API is not ready
)

REM Check Frontend
curl -s http://localhost:3000 >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Frontend is ready
) else (
    echo ✗ Frontend is not ready
)

echo.
echo Medical Image Annotation System is starting up!
echo.
echo Access the application at:
echo   Frontend: http://localhost:3000
echo   Backend API: http://localhost:8000
echo   API Documentation: http://localhost:8000/docs
echo   Neo4j Browser: http://localhost:7474
echo.
echo Default credentials:
echo   Neo4j: neo4j/password
echo.
echo To stop the system, run: docker-compose down
echo To view logs, run: docker-compose logs -f
echo.
pause
