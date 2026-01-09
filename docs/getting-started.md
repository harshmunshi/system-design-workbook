# Getting Started

This guide will help you set up your environment and get ready to start learning system design!

## 📋 Prerequisites

Before you begin, ensure you have:

- **Python 3.9 or higher** installed
- **pip** (Python package manager)
- **Git** (for version control)
- A code editor (VS Code, PyCharm, or your favorite IDE)
- Basic terminal/command line knowledge

## 🔧 Environment Setup

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd system-design-workbook
```

### Step 2: Choose Your Installation Method

=== "uv (Recommended ⚡)"
    **Why uv?** 10-100x faster than pip, better dependency resolution, and Rust-powered!

    ```bash
    # Install uv (one-time setup)
    curl -LsSf https://astral.sh/uv/install.sh | sh
    
    # Create virtual environment
    uv venv
    
    # Activate it
    source .venv/bin/activate  # macOS/Linux
    # OR
    .venv\Scripts\activate  # Windows
    
    # Install everything (including docs)
    uv pip install -e ".[docs]"
    ```

=== "pip (Traditional)"
    ```bash
    # Create virtual environment
    python -m venv venv
    
    # Activate it
    source venv/bin/activate  # macOS/Linux
    # OR
    venv\Scripts\activate  # Windows
    
    # Install dependencies
    pip install --upgrade pip
    pip install -r requirements.txt
    ```

=== "Make (Convenience)"
    ```bash
    # Using uv (recommended)
    make install-uv
    
    # OR using pip
    make install
    ```

You should see `(.venv)` or `(venv)` in your terminal prompt, indicating the virtual environment is active.

### What Gets Installed

- **MkDocs Material**: For viewing documentation
- **Pydantic**: For data validation
- **FastAPI**: For building APIs
- **SQLAlchemy**: For database operations
- **Redis**: For caching
- **pytest**: For running tests
- And more...

### Step 4: Verify Installation

Run this command to verify everything is set up correctly:

```bash
python -c "import pydantic, fastapi, sqlalchemy; print('✅ All core packages installed successfully!')"
```

## 📚 Viewing the Documentation

To view this documentation locally with live reload:

```bash
mkdocs serve
```

Then open your browser to: [http://127.0.0.1:8000](http://127.0.0.1:8000)

!!! tip "Live Reload"
    MkDocs automatically reloads when you make changes to the documentation files. Keep it running while you work through the modules!

## 🏗️ Project Structure

Let's understand the project layout:

```
system-design-workbook/
│
├── docs/                          # Documentation source files
│   ├── index.md                  # Homepage
│   ├── getting-started.md        # This file
│   ├── modules/                  # Module documentation
│   │   ├── module1/
│   │   │   ├── theory.md        # Concepts and explanations
│   │   │   ├── exercises.md     # Practice problems
│   │   │   └── solutions.md     # Solution explanations
│   │   └── ...
│   └── resources.md              # Additional resources
│
├── exercises/                     # Your workspace for exercises
│   ├── module1/
│   │   ├── __init__.py
│   │   ├── exercise1.py
│   │   └── ...
│   └── ...
│
├── solutions/                     # Complete solution code
│   ├── module1/
│   │   ├── __init__.py
│   │   ├── solution1.py
│   │   └── ...
│   └── ...
│
├── tests/                         # Test cases for exercises
│   ├── module1/
│   │   └── test_exercise1.py
│   └── ...
│
├── mkdocs.yml                    # MkDocs configuration
├── requirements.txt              # Python dependencies
└── README.md                     # Project overview
```

## 🎯 How to Use This Workbook

### Learning Workflow

Follow this workflow for each module:

```mermaid
graph TD
    A[Read Theory] --> B[Study Examples]
    B --> C[Attempt Exercises]
    C --> D{Tests Pass?}
    D -->|No| E[Debug & Iterate]
    E --> D
    D -->|Yes| F[Compare with Solutions]
    F --> G[Understand Trade-offs]
    G --> H[Next Module]
```

### 1. Read the Theory

Start with the theory section of each module:

- Read through all concepts
- Run the example code
- Understand the system design principles
- Pay attention to the advanced Python features introduced

### 2. Complete Exercises

Navigate to the exercises folder:

```bash
cd exercises/module1
```

Each exercise file has:
- **Problem description**: What you need to build
- **Starter code**: Basic structure to get you going
- **Test cases**: How to verify your solution

### 3. Run Tests

Test your solutions as you work:

```bash
# Test a specific module
pytest tests/module1/ -v

# Test a specific exercise
pytest tests/module1/test_exercise1.py -v

# Run with detailed output
pytest tests/module1/ -vv
```

!!! success "Test-Driven Learning"
    The tests will guide you toward the correct solution. Read the test failures carefully - they're teaching tools!

### 4. Check Solutions

After completing an exercise (or if you're stuck), check the solutions:

```bash
cd solutions/module1
```

Compare your approach with the provided solution. The solutions documentation explains:
- Why certain approaches were chosen
- Trade-offs considered
- Alternative implementations

### 5. Experiment

Modify the code to explore:
- What happens if you change X?
- How would you handle Y scenario?
- Can you optimize Z further?

## 🧪 Running Examples

Each module includes runnable examples. Here's how to execute them:

### Module 1 - Data Modeling
```bash
python -m solutions.module1.solution1
```

### Module 2 - API Design
```bash
# Start the API server
uvicorn solutions.module2.api:app --reload

# In another terminal, test it
python -m solutions.module2.client
```

### Module 3 - Caching
```bash
# Make sure Redis is running (if applicable)
python -m solutions.module3.solution1
```

## 💻 IDE Setup

### VS Code (Recommended)

Install these extensions for the best experience:

- **Python** (Microsoft)
- **Pylance** (Microsoft)
- **Python Test Explorer**
- **Better Comments**

Recommended settings (`.vscode/settings.json`):

```json
{
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "python.formatting.provider": "black",
  "python.testing.pytestEnabled": true,
  "python.testing.unittestEnabled": false,
  "editor.formatOnSave": true
}
```

### PyCharm

1. Open the project folder
2. Configure the Python interpreter to use the `venv`
3. Enable pytest as the test runner
4. Install plugins: Pydantic, Requirements

## 🐛 Troubleshooting

### Import Errors

If you get import errors, make sure you're running from the project root:

```bash
cd /path/to/system-design-workbook
python -m exercises.module1.exercise1
```

### Virtual Environment Not Activated

If packages aren't found:

=== "macOS/Linux"
    ```bash
    source venv/bin/activate
    ```

=== "Windows"
    ```bash
    venv\Scripts\activate
    ```

### Port Already in Use

If you get "port already in use" errors:

```bash
# Find the process using port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill the process or use a different port
mkdocs serve -a 127.0.0.1:8001
```

## 📖 Additional Resources

Need help with prerequisites? Check out:

- [Python Official Tutorial](https://docs.python.org/3/tutorial/)
- [Type Hints Cheat Sheet](https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

## ✅ Ready to Start?

You're all set! Let's dive into [Module 1: Data Modeling & Validation](modules/module1/theory.md)!

---

!!! question "Need Help?"
    If you encounter any issues during setup, check the [Resources](resources.md) page or open an issue on GitHub.

