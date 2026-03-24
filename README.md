# 🤖 Text-Based Voice Agent

A lightweight, server-friendly text agent that works in **any environment** - local terminal, SSH, Docker, cloud servers, and serverless platforms. No audio dependencies required!

## ✨ Features

- 📝 **Text I/O** - Works over SSH, API, logs
- 🧩 **No Audio Dependencies** - Small Docker images, fast deploy
- ⚡ **Low Resources** - Runs on cheap VPS or serverless
- 🔌 **API-Friendly** - Easy integration with other services
- 📜 **Logging** - Simple to log commands/responses
- 🔄 **Scalable** - Run multiple instances easily

## 🚀 Quick Start

### Local Terminal

```bash
# Install dependencies
pip install -r requirements.txt

# Run interactively
python text_agent.py

# Or run a single command
python text_agent.py "what time is it"
```

### Docker

```bash
# Build
docker build -t text-agent .

# Run
docker run -p 5000:5000 text-agent

# Test
curl http://localhost:5000/health
```

### Docker Compose

```bash
docker-compose up -d
```

## 📁 Project Structure

```
text-agent-deploy/
├── text_agent.py          # Core agent (CLI mode)
├── server_agent.py        # Flask API server
├── scheduled_agent.py     # Scheduled tasks (cron-like)
├── lambda_function.py     # AWS Lambda handler
├── requirements*.txt      # Python dependencies
├── Dockerfile*            # Docker configurations
├── docker-compose.yml     # Multi-service deployment
├── text-agent.service     # systemd service file
└── README.md              # This file
```

## 🎯 Available Commands

| Command | Description |
|---------|-------------|
| `time` | Get current time |
| `date` | Get current date |
| `day` | Get current day of week |
| `hello` | Greet the agent |
| `help` | Show available commands |
| `search <query>` | Search for something |
| `open <site>` | Open a website (google, youtube, github) |
| `status` | Check agent health |
| `exit` | Exit the agent |

## 🔧 Deployment Options

### 1️⃣ Local Terminal

```bash
python text_agent.py
```

### 2️⃣ Remote Server via SSH

```bash
# Connect and run
ssh user@your-server.com "python /path/to/text_agent.py"

# Or use screen/tmux for persistent session
screen -S agent
python text_agent.py
# Ctrl+A, D to detach
```

### 3️⃣ Docker Container

```bash
# Build the image
docker build -t text-agent .

# Run the container
docker run -d -p 5000:5000 --name text-agent text-agent

# View logs
docker logs -f text-agent
```

### 4️⃣ Flask API Server

```bash
# Install server dependencies
pip install -r requirements-server.txt

# Run the API server
python server_agent.py

# Test endpoints
curl http://localhost:5000/health
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"command": "what time is it"}'
```

**API Endpoints:**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/command` | POST | Send command (JSON body) |
| `/api/command/<command>` | GET | Send command (URL) |
| `/api/help` | GET | List available commands |

### 5️⃣ Scheduled Tasks

```bash
# Install dependencies
pip install -r requirements-scheduled.txt

# Run scheduler
python scheduled_agent.py

# Or run a specific task immediately
python scheduled_agent.py morning
```

### 6️⃣ systemd Service (Linux)

```bash
# Copy service file
sudo cp text-agent.service /etc/systemd/system/

# Edit the service file (change user/path)
sudo nano /etc/systemd/system/text-agent.service

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable text-agent
sudo systemctl start text-agent

# Check status
sudo systemctl status text-agent

# View logs
journalctl -u text-agent -f
```

### 7️⃣ AWS Lambda

```bash
# Create deployment package
cd text-agent-deploy
pip install -r requirements-lambda.txt -t ./package
cp lambda_function.py ./package/
cd package && zip -r ../lambda-deployment.zip .

# Upload to AWS Lambda via Console or CLI
aws lambda create-function \
  --function-name text-agent \
  --runtime python3.11 \
  --handler lambda_function.lambda_handler \
  --role arn:aws:iam::YOUR_ACCOUNT:role/lambda-execution-role \
  --zip-file fileb://lambda-deployment.zip
```

### 8️⃣ Docker Compose (Multi-Service)

```bash
# Start all services
docker-compose up -d

# View status
docker-compose ps

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

## 🔐 Security

The agent includes built-in security features:

- **Input Sanitization** - Prevents injection attacks
- **Rate Limiting** - API endpoints are rate-limited
- **Non-Root User** - Docker containers run as non-root
- **Environment Variables** - Sensitive config via `.env`

### Production Checklist

- [ ] Change `SECRET_KEY` in `.env`
- [ ] Use HTTPS/TLS for API endpoints
- [ ] Configure firewall rules
- [ ] Set up log rotation
- [ ] Enable monitoring/alerting
- [ ] Regular security updates

## 🧪 Testing

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests
pytest

# Run with coverage
pytest --cov=.

# Lint
flake8 .
black --check .
```

### Manual Testing

```bash
# Health check
curl http://localhost:5000/health

# Send commands
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"command": "what time is it"}'

curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"command": "hello"}'

curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"command": "help"}'
```

## 📊 Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `AGENT_HOST` | `0.0.0.0` | Server bind address |
| `AGENT_PORT` | `5000` | Server port |
| `AGENT_DEBUG` | `false` | Enable debug mode |
| `FLASK_ENV` | `production` | Flask environment |
| `SECRET_KEY` | *(required)* | Flask secret key |
| `LOG_LEVEL` | `INFO` | Logging level |
| `TZ` | `UTC` | Timezone for scheduled tasks |

## 🛠️ Development

### Setup Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dev dependencies
pip install -r requirements-dev.txt

# Run in development mode
python server_agent.py
```

### Code Style

```bash
# Format code
black .

# Lint
flake8 .

# Type check
mypy .
```

## 📝 License

MIT License - See LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📞 Support

- **Issues:** GitHub Issues
- **Discussions:** GitHub Discussions

---

**Built with ❤️ for server environments everywhere!**
