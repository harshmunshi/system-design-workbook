# Quick Start Guide

Get up and running with the System Design Workbook in 5 minutes!

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

## Installation

Choose your preferred installation method:

### Option A: Using uv (⚡ Recommended - 10x faster!)

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Navigate to project
cd system-design-workbook

# Create virtual environment and install
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
uv pip install -e ".[docs]"
```

### Option B: Using pip (Traditional)

```bash
# Navigate to project
cd system-design-workbook

# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Option C: Using Make

```bash
make install-uv  # For uv
# OR
make install     # For pip
```

## View Documentation

Start the documentation server:

```bash
mkdocs serve
```

Or using Make:
```bash
make serve
```

Then open your browser to: **http://127.0.0.1:8000**

## Your First Exercise

Let's try Module 1, Exercise 1:

```bash
cd exercises/module1
python exercise1.py
```

Read the instructions in the file and complete the TODOs!

## Learning Path

Follow these steps:

1. **Read the theory** for each module (`docs/modules/moduleX/theory.md`)
2. **Complete exercises** (`exercises/moduleX/exerciseY.py`)
3. **Check solutions** (`solutions/moduleX/solutionY.py`)
4. **Move to next module**

## Module Overview

### Module 1: Data Modeling (3-4 hours)
- Dataclasses and Pydantic
- Example: E-commerce Product Catalog
- Files: `exercises/module1/`

### Module 2: API Design (4-5 hours)
- Enums, Protocols, ABC
- Example: URL Shortener
- Files: `exercises/module2/`

### Module 3: Caching & Performance (4-5 hours)
- Decorators, Context Managers
- Example: Social Media Feed
- Files: `exercises/module3/`

### Module 4: Database Design (5-6 hours)
- Generators, Async/Await, Transactions
- Example: Hotel Booking System
- Files: `exercises/module4/`

### Module 5: Event-Driven Systems (6-8 hours)
- Async Programming, Queues
- Example: Notification Service
- Files: `exercises/module5/`

### Module 6: Real-Time Messaging (6-8 hours)
- WebSockets, Real-Time Communication
- Example: WhatsApp Messenger
- Files: `exercises/module6/`

## Tips for Success

1. **Type the code** - Don't copy/paste; typing helps learning
2. **Run frequently** - Test your code often
3. **Read errors carefully** - They guide you to the solution
4. **Experiment** - Try modifying examples
5. **Take breaks** - These are complex topics

## Getting Help

- Read the theory documentation
- Check the solution files for guidance
- Review the examples in theory sections
- Open an issue on GitHub

## What You'll Build

By the end of this workbook, you'll have built:

- ✅ Product catalog with validation
- ✅ URL shortener service
- ✅ High-performance feed system
- ✅ Hotel booking system with transactions
- ✅ Multi-channel notification service
- ✅ Real-time messaging system (WhatsApp-like)

## Next Steps

1. Open the documentation: `mkdocs serve`
2. Read Module 1 theory
3. Complete Module 1 exercises
4. Check your solutions
5. Move to Module 2

Happy learning! 🚀

---

**Need help?** Check the full documentation at http://127.0.0.1:8000 after running `mkdocs serve`.

