# VeriLex AI Backend - Deployment Guide

Complete guide for deploying VeriLex AI backend to production environments.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [Database Setup](#database-setup)
5. [Environment Configuration](#environment-configuration)
6. [Production Deployment](#production-deployment)
7. [Monitoring & Logging](#monitoring--logging)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### System Requirements

- **OS**: Linux (Ubuntu 20.04+), macOS, or Windows with WSL2
- **Python**: 3.11+
- **PostgreSQL**: 13+
- **Redis**: 6+
- **Docker**: 20.10+ (optional, for containerized deployment)
- **Docker Compose**: 1.29+ (optional)

### Required Tools

```bash
# Install Python 3.11+
python3 --version

# Install pip
pip3 --version

# Install PostgreSQL client
sudo apt-get install postgresql-client

# Install Docker (optional)
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

---

## Local Development

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/verilex-backend.git
cd verilex-backend
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
nano .env
```

### 5. Initialize Database

```bash
# Create database
createdb verilex_db

# Run migrations
alembic upgrade head
```

### 6. Start Development Server

```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Access the API at `http://localhost:8000`
View API docs at `http://localhost:8000/docs`

---

## Docker Deployment

### 1. Build Docker Image

```bash
docker build -t verilex-backend:latest .
```

### 2. Run with Docker Compose

```bash
# Copy environment file
cp .env.example .env

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

### 3. Verify Services

```bash
# Check running containers
docker-compose ps

# Test backend health
curl http://localhost:8000/health

# Test database connection
docker-compose exec backend python -c "from db import engine; print('DB OK')"

# Test Redis connection
docker-compose exec redis redis-cli ping
```

### 4. Database Migrations in Docker

```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Create new migration
docker-compose exec backend alembic revision --autogenerate -m "Add new column"
```

---

## Database Setup

### PostgreSQL Configuration

```bash
# Connect to PostgreSQL
psql -U postgres

# Create user
CREATE USER verilex WITH PASSWORD 'secure_password';

# Create database
CREATE DATABASE verilex_db OWNER verilex;

# Grant privileges
GRANT ALL PRIVILEGES ON DATABASE verilex_db TO verilex;

# Connect to database
\c verilex_db

# Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
```

### Run Migrations

```bash
# Using Alembic
alembic upgrade head

# Verify tables created
psql -U verilex -d verilex_db -c "\dt"
```

### Backup Database

```bash
# Backup
pg_dump -U verilex verilex_db > backup_$(date +%Y%m%d_%H%M%S).sql

# Restore
psql -U verilex verilex_db < backup.sql
```

---

## Environment Configuration

### Required Environment Variables

```bash
# Application
APP_NAME=VeriLex AI
APP_VERSION=1.0.0
DEBUG=false
ENVIRONMENT=production

# Server
HOST=0.0.0.0
PORT=8000
WORKERS=4

# Database
DATABASE_URL=postgresql://verilex:password@localhost:5432/verilex_db
DATABASE_ECHO=false
DATABASE_POOL_SIZE=20

# Redis
REDIS_URL=redis://localhost:6379/0
REDIS_CACHE_TTL=3600

# JWT
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# LLM (OpenAI)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4
LLM_PROVIDER=openai
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2000

# CORS
CORS_ORIGINS=["http://localhost:3000", "https://yourdomain.com"]

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
```

### Create .env File

```bash
cat > .env << EOF
# Application
APP_NAME=VeriLex AI
APP_VERSION=1.0.0
DEBUG=false
ENVIRONMENT=production

# Server
HOST=0.0.0.0
PORT=8000
WORKERS=4

# Database
DATABASE_URL=postgresql://verilex:password@db.example.com:5432/verilex_db
DATABASE_ECHO=false
DATABASE_POOL_SIZE=20

# Redis
REDIS_URL=redis://redis.example.com:6379/0
REDIS_CACHE_TTL=3600

# JWT
SECRET_KEY=$(openssl rand -hex 32)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# LLM
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4
LLM_PROVIDER=openai
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2000

# CORS
CORS_ORIGINS=["https://yourdomain.com"]

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
EOF
```

---

## Production Deployment

### Option 1: AWS EC2 + RDS + ElastiCache

```bash
# 1. Launch EC2 instance (Ubuntu 20.04)
# 2. Create RDS PostgreSQL instance
# 3. Create ElastiCache Redis cluster
# 4. Update security groups to allow connections

# SSH into EC2
ssh -i key.pem ubuntu@your-instance-ip

# Install dependencies
sudo apt-get update
sudo apt-get install -y python3.11 python3-pip git

# Clone and setup
git clone https://github.com/yourusername/verilex-backend.git
cd verilex-backend
pip install -r requirements.txt

# Configure environment
nano .env
# Update DATABASE_URL and REDIS_URL with RDS/ElastiCache endpoints

# Run migrations
alembic upgrade head

# Start with systemd
sudo cp verilex-backend.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable verilex-backend
sudo systemctl start verilex-backend
```

### Option 2: Docker on AWS ECS

```bash
# Build and push image
docker build -t verilex-backend:latest .
docker tag verilex-backend:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/verilex-backend:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/verilex-backend:latest

# Create ECS task definition
# Create ECS service
# Configure load balancer
```

### Option 3: Kubernetes

```bash
# Create namespace
kubectl create namespace verilex

# Create secrets
kubectl create secret generic verilex-secrets \
  --from-literal=database-url=postgresql://... \
  --from-literal=redis-url=redis://... \
  --from-literal=secret-key=... \
  -n verilex

# Deploy
kubectl apply -f k8s/deployment.yaml -n verilex
kubectl apply -f k8s/service.yaml -n verilex
kubectl apply -f k8s/ingress.yaml -n verilex

# Verify
kubectl get pods -n verilex
kubectl get svc -n verilex
```

### Option 4: Heroku

```bash
# Login to Heroku
heroku login

# Create app
heroku create verilex-backend

# Add PostgreSQL addon
heroku addons:create heroku-postgresql:standard-0 -a verilex-backend

# Add Redis addon
heroku addons:create heroku-redis:premium-0 -a verilex-backend

# Set environment variables
heroku config:set APP_NAME="VeriLex AI" -a verilex-backend
heroku config:set SECRET_KEY=$(openssl rand -hex 32) -a verilex-backend

# Deploy
git push heroku main

# Run migrations
heroku run alembic upgrade head -a verilex-backend

# View logs
heroku logs --tail -a verilex-backend
```

---

## Monitoring & Logging

### Application Monitoring

```bash
# Health check endpoint
curl http://localhost:8000/health

# Prometheus metrics (if enabled)
curl http://localhost:8000/metrics

# Application logs
tail -f logs/app.log

# Error logs
tail -f logs/error.log
```

### Database Monitoring

```bash
# Connect to database
psql -U verilex -d verilex_db

# Check connections
SELECT datname, count(*) FROM pg_stat_activity GROUP BY datname;

# Check slow queries
SELECT query, mean_time FROM pg_stat_statements ORDER BY mean_time DESC;

# Check table sizes
SELECT schemaname, tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) 
FROM pg_tables ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

### Redis Monitoring

```bash
# Connect to Redis
redis-cli

# Check memory usage
INFO memory

# Check connected clients
INFO clients

# Monitor commands
MONITOR

# Check key statistics
INFO keyspace
```

### Logging Setup

```bash
# Configure structured logging
# Logs are output as JSON for easy parsing

# Example log entry
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "INFO",
  "logger": "api.routes.auth",
  "message": "User logged in successfully",
  "user_id": "uuid",
  "request_id": "req-123",
  "duration_ms": 145
}
```

---

## Troubleshooting

### Common Issues

#### 1. Database Connection Error

```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Verify connection string
psql -U verilex -d verilex_db -c "SELECT 1"

# Check firewall rules
sudo ufw status
```

#### 2. Redis Connection Error

```bash
# Check Redis is running
redis-cli ping

# Verify connection string
redis-cli -u redis://localhost:6379/0 ping
```

#### 3. Application Won't Start

```bash
# Check logs
python -m uvicorn main:app --reload

# Verify Python version
python --version

# Check dependencies
pip list | grep -i verilex

# Run type checking
mypy main.py
```

#### 4. High Memory Usage

```bash
# Check database connections
SELECT count(*) FROM pg_stat_activity;

# Kill idle connections
SELECT pg_terminate_backend(pid) FROM pg_stat_activity 
WHERE state = 'idle' AND query_start < now() - interval '1 hour';

# Clear Redis cache
redis-cli FLUSHDB
```

#### 5. Slow API Responses

```bash
# Enable query logging
# In .env: DATABASE_ECHO=true

# Check slow queries
SELECT query, calls, mean_time FROM pg_stat_statements 
ORDER BY mean_time DESC LIMIT 10;

# Create indexes if needed
CREATE INDEX idx_user_email ON users(email);
CREATE INDEX idx_document_user_id ON documents(user_id);
```

### Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
export DEBUG=true

# Run with verbose output
python -m uvicorn main:app --reload --log-level debug

# Check request/response
curl -v http://localhost:8000/api/health
```

---

## Security Checklist

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Enable HTTPS/SSL certificates
- [ ] Configure CORS properly
- [ ] Set strong database passwords
- [ ] Enable database backups
- [ ] Configure firewall rules
- [ ] Enable rate limiting
- [ ] Set up monitoring and alerts
- [ ] Regular security updates
- [ ] Implement API key rotation
- [ ] Enable audit logging
- [ ] Configure DDoS protection

---

## Performance Optimization

### Database Optimization

```sql
-- Create indexes
CREATE INDEX idx_user_email ON users(email);
CREATE INDEX idx_document_user_id ON documents(user_id);
CREATE INDEX idx_contract_risk_score ON contracts(risk_score);
CREATE INDEX idx_report_created_at ON reports(created_at);

-- Analyze query plans
EXPLAIN ANALYZE SELECT * FROM contracts WHERE risk_score > 75;

-- Vacuum and analyze
VACUUM ANALYZE;
```

### Application Optimization

```python
# Use connection pooling (already configured)
# Use Redis caching for frequently accessed data
# Implement pagination for large datasets
# Use async/await for I/O operations
# Monitor and optimize slow endpoints
```

### Infrastructure Optimization

```bash
# Use CDN for static assets
# Enable gzip compression (configured in Nginx)
# Use load balancing for multiple instances
# Configure auto-scaling
# Monitor resource usage
```

---

## Support

For deployment support and issues, contact: deployment@verilex.ai

---

## License

VeriLex AI Backend © 2024. All rights reserved.
