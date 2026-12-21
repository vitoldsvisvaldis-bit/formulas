# Contributing

Thank you for your interest in contributing to Golden Greens Crop! We welcome contributions from the community.

## Development Setup

### Prerequisites
- Python 3.8+
- Node.js 16+ (for frontend modules)
- Docker (optional, for containerized development)

### Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/golden-greens-crop.git`
3. Set up development environments for active modules:

#### Greenhouse Controller
```bash
cd core/greenhouse-controller
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
python app.py
```

#### AgTech Catalog
```bash
cd modules/agtech-catalog/backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

## Code Standards

### Python
- Follow PEP 8 style guidelines
- Use type hints for function parameters and return values
- Write docstrings for all public functions and classes
- Use snake_case for variables and functions, PascalCase for classes

### JavaScript
- Use ES6+ features
- Follow consistent indentation (2 spaces)
- Use camelCase for variables and functions

### Commit Messages
- Use clear, descriptive commit messages
- Start with a verb (Add, Fix, Update, Remove)
- Keep first line under 50 characters
- Reference issue numbers when applicable

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes with tests
3. Ensure all tests pass
4. Update documentation if needed
5. Submit a pull request with a clear description

## Repository Structure

- `/core` - Production-critical services
- `/modules` - Supporting modules
- `/archive` - Legacy and experimental code
- `/docs` - Documentation

## Testing

Run tests for individual modules in their respective directories. Ensure all dependencies are installed before running tests.

## Reporting Issues

- Use GitHub Issues to report bugs
- Provide detailed steps to reproduce
- Include environment information (OS, Python version, etc.)
- Attach relevant logs or screenshots

## Code of Conduct

This project follows a code of conduct to ensure a welcoming environment for all contributors. By participating, you agree to:

- Be respectful and inclusive
- Focus on constructive feedback
- Accept responsibility for mistakes
- Show empathy towards other contributors