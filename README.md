# SmartResume Agent System

A sophisticated AI-powered resume optimization system built with multi-agent architecture. This system analyzes job descriptions and automatically optimizes resumes to maximize ATS compatibility and job match scores.

## 🚀 Features

- **Multi-Agent Architecture**: Specialized AI agents for different tasks
- **Job Analysis**: Intelligent parsing and analysis of job descriptions
- **Resume Optimization**: Automatic content enhancement and keyword optimization
- **ATS Compatibility**: Optimized for Applicant Tracking Systems
- **Database Integration**: Persistent storage with Supabase
- **RESTful API**: Complete API for frontend integration
- **Document Processing**: Support for PDF, DOCX, and TXT formats
- **Quality Assurance**: Automated validation and scoring

## 🏗️ Architecture

The system consists of several specialized agents:

- **Resume Parser**: Extracts and structures resume content
- **Job Analyst**: Analyzes job descriptions and requirements
- **Skill Matcher**: Matches candidate skills with job requirements
- **Content Optimizer**: Optimizes resume content for better matching
- **Quality Assurance**: Validates and scores optimized resumes
- **Coordinator**: Orchestrates the entire workflow

## 📋 Prerequisites

- Python 3.8+
- OpenAI API key
- Supabase account and project
- Git

## 🔧 Installation

1. **Clone the repository**:

   ```bash
   git clone https://github.com/sharathodepalli/resumeagent-backend.git
   cd resumeagent-backend
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Setup**:

   ```bash
   cp .env.example .env
   ```

   Update the `.env` file with your credentials:

   ```env
   OPENAI_API_KEY=your-openai-api-key
   ANTHROPIC_API_KEY=your-anthropic-api-key  # Optional
   SUPABASE_URL=your-supabase-project-url
   SUPABASE_ANON_KEY=your-supabase-anon-key
   SUPABASE_SERVICE_ROLE_KEY=your-supabase-service-role-key
   ```

4. **Database Setup**:
   ```bash
   python simple_db_setup.py
   ```

## 🚀 Quick Start

1. **Start the application**:

   ```bash
   python quick_start.py
   ```

2. **Access the API**:
   - API Documentation: `http://localhost:8000/docs`
   - Health Check: `http://localhost:8000/health`

## 📚 API Usage

### Start a Resume Optimization Workflow

```bash
curl -X POST "http://localhost:8000/api/workflows" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_content": "Your resume content here",
    "job_description": "Job description to optimize for"
  }'
```

### Check Workflow Status

```bash
curl -X GET "http://localhost:8000/api/workflows/{workflow_id}"
```

### Download Optimized Resume

```bash
curl -X GET "http://localhost:8000/api/workflows/{workflow_id}/download" \
  --output optimized-resume.docx
```

## 🧪 Testing

Run the test suite:

```bash
# Core functionality tests
python test_core.py

# Database integration tests
python test_database_integration.py

# Keyword extraction tests
python test_keyword_extraction.py
```

## 📖 Documentation

- [API Integration Guide](API_INTEGRATION_GUIDE.md)
- [Database Integration](DATABASE_INTEGRATION_README.md)
- [Supabase Setup Guide](SUPABASE_SETUP_GUIDE.md)
- [Architecture Documentation](docs/ARCHITECTURE.md)
- [Frontend Development Guide](FRONTEND_DEVELOPMENT_COMPLETE.md)

## 🔒 Security

- All sensitive data is stored in environment variables
- API keys and database credentials are never committed to the repository
- Supabase provides row-level security for data protection
- Input validation and sanitization implemented throughout

## 🛠️ Development

### Project Structure

```
src/
├── agents/          # AI agent implementations
├── database/        # Database models and operations
├── models/          # Data models and schemas
├── utils/           # Utility functions
├── config.py        # Configuration management
└── main.py          # Main application entry point

database/            # Database schema and migrations
docs/               # Documentation
tests/              # Test files
```

### Adding New Features

1. Create feature branch: `git checkout -b feature/new-feature`
2. Implement changes with tests
3. Update documentation
4. Submit pull request

## 🚀 Deployment

### Production Deployment

```bash
python deploy.py
```

### Environment Configuration

Update environment variables for production:

- Set `ENVIRONMENT=production`
- Set `DEBUG=false`
- Configure proper domain in `ALLOWED_ORIGINS`
- Use production database credentials

## 📊 Monitoring

The system includes comprehensive logging and monitoring:

- Request/response logging
- Performance metrics
- Error tracking
- Database operation monitoring

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:

- Create an issue in the GitHub repository
- Check the documentation in the `docs/` directory
- Review the troubleshooting guides

## 🔄 Changelog

### v1.0.0

- Initial release
- Multi-agent resume optimization system
- Supabase database integration
- RESTful API with comprehensive endpoints
- Complete documentation and setup guides

---

**Built with ❤️ using Python, FastAPI, OpenAI, and Supabase**
