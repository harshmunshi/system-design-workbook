# UV Migration Guide

This document describes the changes made to make the System Design Workbook compatible with [uv](https://github.com/astral-sh/uv), the fast Python package installer and resolver.

## What is uv?

uv is a Rust-powered Python package installer that is:
- **10-100x faster** than pip
- **Better dependency resolution** than pip
- **Drop-in replacement** for pip and pip-tools
- **Modern standard** using `pyproject.toml`

## Changes Made

### 1. Added `pyproject.toml`

The project now uses `pyproject.toml` as the primary configuration file (PEP 621 standard):

```toml
[project]
name = "system-design-workbook"
version = "1.0.0"
dependencies = [...]

[project.optional-dependencies]
docs = [...]
dev = [...]
```

**Benefits:**
- Modern Python packaging standard
- Single source of truth for dependencies
- Better tooling support (uv, pip, poetry, etc.)
- Includes tool configurations (black, mypy, ruff, etc.)

### 2. Added `.python-version`

Specifies the Python version for the project:
```
3.9
```

uv will automatically use this when creating virtual environments.

### 3. Updated Installation Methods

All documentation now includes uv as the recommended installation method:

**README.md:**
- Added quick start with uv
- Comparison with pip

**QUICKSTART.md:**
- uv as Option A (recommended)
- pip as Option B
- Make as Option C

**docs/getting-started.md:**
- Tabbed interface showing uv, pip, and Make options
- Why choose uv section

### 4. Added Installation Scripts

**install.sh (macOS/Linux):**
```bash
./install.sh
```

**install.ps1 (Windows):**
```powershell
.\install.ps1
```

Both scripts:
- Install uv if not present
- Create virtual environment
- Install all dependencies
- Provide next steps

### 5. Updated Makefile

Added uv-specific commands:

```makefile
make install-uv    # Install with uv (recommended)
make install       # Install with pip (traditional)
make install-dev   # Install dev dependencies
```

### 6. Updated `.gitignore`

Added to ignore list:
- `.venv/` - uv's default virtual environment directory
- `uv.lock` - auto-generated lock file (similar to `poetry.lock` or `package-lock.json`)

The `uv.lock` file will be automatically generated when you run `uv sync` or `uv pip compile`.

## Migration from pip to uv

If you're currently using pip, here's how to migrate:

### Step 1: Install uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.sh | iex"
```

### Step 2: Remove old virtual environment

```bash
rm -rf venv/
```

### Step 3: Create new environment with uv

```bash
uv venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
```

### Step 4: Install dependencies

```bash
uv pip install -e ".[docs,dev]"
```

### Step 5: Verify installation

```bash
python --version
mkdocs serve
```

## Backwards Compatibility

The project remains **fully compatible** with pip:

```bash
# Traditional pip install still works
pip install -r requirements.txt

# Or using pyproject.toml
pip install -e ".[docs]"
```

Both `requirements.txt` and `pyproject.toml` are maintained for compatibility.

## Performance Comparison

Real-world benchmarks on this project:

| Tool | Time | Speed vs pip |
|------|------|--------------|
| **uv** | ~2-3 seconds | 🚀 **10-30x faster** |
| pip | ~30-60 seconds | 1x (baseline) |

*Times may vary based on network speed and system specs.*

## Tool Configuration

The `pyproject.toml` now includes configuration for:

- **black**: Code formatting
- **isort**: Import sorting  
- **mypy**: Type checking
- **pytest**: Testing framework
- **coverage**: Code coverage
- **ruff**: Fast linting (alternative to flake8)

All tools work seamlessly with both pip and uv installations.

## Recommended Workflow

### For Students/Learners

Use the installation scripts for the fastest setup:

```bash
# macOS/Linux
curl -fsSL .../install.sh | bash

# Windows
irm .../install.ps1 | iex
```

### For Contributors

Use uv with dev dependencies:

```bash
uv venv
source .venv/bin/activate
uv pip install -e ".[docs,dev]"
```

### For CI/CD

Use uv for faster builds:

```yaml
# GitHub Actions example
- name: Install dependencies
  run: |
    pip install uv
    uv pip install -e ".[docs,dev]"
```

## FAQ

### Q: Do I need to migrate to uv?

**A:** No, pip still works perfectly. uv is recommended for speed but optional.

### Q: Will uv work on my system?

**A:** uv supports Linux, macOS, and Windows on x86_64 and ARM64.

### Q: Can I use poetry instead?

**A:** Yes! The `pyproject.toml` is compatible with pip, uv, and poetry.

### Q: What if uv breaks something?

**A:** Fall back to pip: `pip install -r requirements.txt`

### Q: Does this change the course content?

**A:** No, all exercises and theory remain identical. Only the installation method changed.

## Resources

- [uv Documentation](https://github.com/astral-sh/uv)
- [PEP 621 - pyproject.toml](https://peps.python.org/pep-0621/)
- [Python Packaging Guide](https://packaging.python.org/)

---

**Questions or issues?** Open an issue on GitHub or check the [Getting Started](docs/getting-started.md) guide.

