# System Design Workbook 🎓

A comprehensive, university-style workbook for learning system design through practical Python examples. This workbook takes you from basic data modeling to event-driven architectures, using real-world product examples.

## ⚡ Quick Start

### One-Line Install (macOS/Linux)

```bash
curl -fsSL https://raw.githubusercontent.com/yourusername/system-design-workbook/main/install.sh | bash
```

### One-Line Install (Windows PowerShell)

```powershell
irm https://raw.githubusercontent.com/yourusername/system-design-workbook/main/install.ps1 | iex
```

### Manual Install

```bash
# Using uv (recommended - 10x faster!)
curl -LsSf https://astral.sh/uv/install.sh | sh
uv venv && source .venv/bin/activate
uv pip install -e ".[docs]"
mkdocs serve
```

Then open http://127.0.0.1:8000 🚀

## 📚 What You'll Learn

This workbook consists of 6 progressive modules, each building on the previous:

### Module 1: Data Modeling & Validation
**Example: E-commerce Product Catalog**
- Python Concepts: `dataclasses`, `Pydantic`, type hints, validators
- System Design: Data modeling, validation strategies, serialization

### Module 2: API Design & Service Communication
**Example: URL Shortener Service**
- Python Concepts: `Enums`, `Protocols`, `Abstract Base Classes (ABC)`
- System Design: REST API design, service boundaries, error handling

### Module 3: Caching & Performance Optimization
**Example: Social Media Feed**
- Python Concepts: Decorators, context managers, descriptors
- System Design: Caching strategies, rate limiting, performance optimization

### Module 4: Database Design & Persistence
**Example: Hotel Booking System**
- Python Concepts: Generators, `async/await`, context managers
- System Design: Database modeling, transactions, concurrent access, ACID properties

### Module 5: Event-Driven Architecture
**Example: Notification Service**
- Python Concepts: Async programming, queues, protocols
- System Design: Message queues, event sourcing, eventual consistency, distributed systems

### Module 6: Real-Time Messaging System Design
**Example: WhatsApp Messenger**
- Python Concepts: WebSockets, real-time communication, message protocols
- System Design: WhatsApp's design philosophy, scalability for billions of messages, E2E encryption, delivery guarantees

## 🚀 Getting Started

### Prerequisites
- Python 3.9 or higher
- Basic understanding of Python programming
- Familiarity with web concepts (HTTP, REST APIs)

### Installation

#### Option 1: Using uv (Recommended - Fast!)

[uv](https://github.com/astral-sh/uv) is a fast Python package installer and resolver.

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone and setup
git clone <repository-url>
cd system-design-workbook

# Create virtual environment and install dependencies
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e ".[docs]"

# View documentation
mkdocs serve
```

#### Option 2: Using pip

```bash
git clone <repository-url>
cd system-design-workbook

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# View documentation
mkdocs serve
```

Then open http://127.0.0.1:8000 in your browser.

## 📖 How to Use This Workbook

1. **Read the Theory**: Each module starts with comprehensive theory documentation explaining the concepts and system design principles.

2. **Study the Examples**: Real-world examples demonstrate how concepts apply to actual products.

3. **Complete Exercises**: Practice what you've learned with hands-on coding exercises.

4. **Check Solutions**: Compare your solutions with the provided implementations.

5. **Build Projects**: Apply your knowledge to the module projects.

## 🏗️ Project Structure

```
system-design-workbook/
├── docs/                      # MkDocs documentation
│   ├── index.md
│   ├── getting-started.md
│   └── modules/
│       ├── module1/          # Data Modeling
│       ├── module2/          # API Design
│       ├── module3/          # Caching
│       ├── module4/          # Database Design
│       └── module5/          # Event-Driven
├── exercises/                 # Exercise code
│   ├── module1/
│   ├── module2/
│   ├── module3/
│   ├── module4/
│   └── module5/
├── solutions/                 # Solution code
├── tests/                     # Test cases
├── mkdocs.yml                # MkDocs configuration
└── requirements.txt          # Python dependencies
```

## 🎯 Learning Path

Each module is designed to be completed in order, as concepts build upon each other:

1. Start with Module 1 to understand data modeling fundamentals
2. Progress through Module 2 for API design patterns
3. Learn optimization techniques in Module 3
4. Master database design in Module 4
5. Understand distributed systems in Module 5
6. Complete your journey with real-time messaging (WhatsApp) in Module 6

## 🧪 Running Tests

Each module includes tests to verify your solutions:

```bash
# Run all tests
pytest

# Run tests for a specific module
pytest tests/module1/

# Run with coverage
pytest --cov=exercises --cov-report=html
```

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

---

Happy Learning! 🚀

