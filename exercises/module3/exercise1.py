"""
Exercise 1: Caching Decorators

Implement various caching decorators for performance optimization.
"""

from functools import wraps
from time import time
from typing import Callable, Any
from collections import OrderedDict


# TODO: Implement simple_cache decorator
def simple_cache(func: Callable) -> Callable:
    """
    Simple memoization cache without expiration.
    
    Cache function results based on arguments.
    """
    pass


# TODO: Implement cache_with_ttl decorator factory
def cache_with_ttl(ttl_seconds: int):
    """
    Cache decorator with time-to-live.
    
    Args:
        ttl_seconds: Time to live in seconds
    
    Returns:
        Decorator function
    """
    pass


# TODO: Implement cache_with_max_size decorator factory
def cache_with_max_size(max_size: int):
    """
    LRU cache decorator with maximum size.
    
    Args:
        max_size: Maximum number of cached items
    
    Returns:
        Decorator function
    """
    pass


# TODO: Implement timing_decorator
def timing_decorator(func: Callable) -> Callable:
    """
    Decorator to measure and log function execution time.
    
    Logs warning if execution takes > 100ms.
    """
    pass


if __name__ == "__main__":
    import time
    
    # Test simple_cache
    print("=== Testing simple_cache ===")
    
    @simple_cache
    def expensive_computation(n: int) -> int:
        """Simulates expensive operation."""
        print(f"Computing for {n}...")
        time.sleep(0.1)
        return n * n
    
    result1 = expensive_computation(5)  # Should compute
    result2 = expensive_computation(5)  # Should use cache
    print(f"Results: {result1}, {result2}\n")
    
    # Test cache_with_ttl
    print("=== Testing cache_with_ttl ===")
    
    @cache_with_ttl(2)
    def get_data(key: str) -> str:
        print(f"Fetching {key}...")
        return f"Data for {key}"
    
    data1 = get_data("test")  # Should fetch
    data2 = get_data("test")  # Should use cache
    time.sleep(2.1)  # Wait for TTL
    data3 = get_data("test")  # Should fetch again
    print()
    
    # Test timing_decorator
    print("=== Testing timing_decorator ===")
    
    @timing_decorator
    def slow_function():
        time.sleep(0.15)
        return "Done"
    
    result = slow_function()

