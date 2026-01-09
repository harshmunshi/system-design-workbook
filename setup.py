"""Setup script for the System Design Workbook."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="system-design-workbook",
    version="1.0.0",
    author="System Design Workbook",
    description="A university-style workbook for learning system design through Python",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/system-design-workbook",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "Topic :: Education",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.9",
    install_requires=[
        "pydantic>=2.5.3",
        "pydantic-settings>=2.1.0",
        "redis>=5.0.1",
        "fastapi>=0.109.0",
        "uvicorn>=0.27.0",
        "httpx>=0.26.0",
        "sqlalchemy>=2.0.25",
        "alembic>=1.13.1",
        "aiosqlite>=0.19.0",
        "aio-pika>=9.3.1",
        "celery>=5.3.6",
        "pytest>=7.4.4",
        "pytest-asyncio>=0.23.3",
        "pytest-cov>=4.1.0",
        "python-dotenv>=1.0.0",
        "faker>=22.0.0",
    ],
    extras_require={
        "docs": [
            "mkdocs==1.5.3",
            "mkdocs-material==9.5.3",
        ],
        "dev": [
            "black",
            "flake8",
            "mypy",
            "isort",
        ],
    },
)

