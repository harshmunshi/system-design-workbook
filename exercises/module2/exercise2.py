"""
Exercise 2: Storage with Protocols

Implement multiple storage backends using Protocols for flexibility.
"""

from typing import Protocol, Optional, List
import json
from pathlib import Path
import random
import string


# TODO: Import Link and LinkStatus from exercise1
# from exercise1 import Link, LinkStatus


# TODO: Define LinkStorage protocol
class LinkStorage(Protocol):
    """Protocol for link storage implementations."""
    pass


# TODO: Implement InMemoryStorage
class InMemoryStorage:
    """In-memory storage for links."""
    
    def __init__(self):
        # TODO: Initialize storage
        pass


# TODO: Implement FileStorage
class FileStorage:
    """File-based storage for links (JSON)."""
    
    def __init__(self, filepath: str):
        # TODO: Initialize with file path
        pass
    
    def _load(self) -> dict:
        """Load links from file."""
        pass
    
    def _save_to_file(self, data: dict) -> None:
        """Save links to file."""
        pass


# TODO: Define CodeGenerator protocol
class CodeGenerator(Protocol):
    """Protocol for code generation."""
    pass


# TODO: Implement RandomCodeGenerator
class RandomCodeGenerator:
    """Generate random alphanumeric codes."""
    
    def __init__(self, storage: LinkStorage):
        # TODO: Store reference to check uniqueness
        pass
    
    def generate(self, length: int = 6) -> str:
        """
        Generate a unique random code.
        
        Keep generating until we get a code that doesn't exist.
        """
        pass


if __name__ == "__main__":
    from datetime import datetime
    from exercise1 import Link, LinkStatus
    
    # Test in-memory storage
    print("=== In-Memory Storage ===")
    storage = InMemoryStorage()
    
    link1 = Link(
        code="test1",
        original_url="https://example.com",
        status=LinkStatus.ACTIVE,
        created_at=datetime.now()
    )
    
    storage.save(link1)
    retrieved = storage.get("test1")
    print(f"Retrieved: {retrieved.code if retrieved else 'None'}")
    print(f"Exists: {storage.exists('test1')}")
    
    # Test code generator
    print("\n=== Code Generator ===")
    generator = RandomCodeGenerator(storage)
    for i in range(5):
        code = generator.generate(6)
        print(f"Generated code {i+1}: {code}")

