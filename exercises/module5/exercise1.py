"""
Exercise 1: Async Queues and Workers

Implement async queue processing with worker pool pattern.
"""

import asyncio
from asyncio import Queue, PriorityQueue
from dataclasses import dataclass, field
from typing import Any
from datetime import datetime


@dataclass(order=True)
class PrioritizedNotification:
    """Notification with priority for queue."""
    priority: int
    notification: Any = field(compare=False)


# TODO: Implement producer
async def produce_notifications(queue: PriorityQueue, count: int):
    """
    Produce notifications with different priorities.
    
    Args:
        queue: Priority queue to add notifications to
        count: Number of notifications to produce
    """
    pass


# TODO: Implement worker
async def process_worker(worker_id: int, queue: PriorityQueue):
    """
    Worker that processes notifications from queue.
    
    Args:
        worker_id: ID of this worker
        queue: Queue to process from
    """
    pass


# TODO: Implement metrics tracking
class MetricsTracker:
    """Track processing metrics."""
    
    def __init__(self):
        # TODO: Initialize counters
        pass
    
    def record_processed(self, processing_time: float):
        """Record a processed notification."""
        pass
    
    def get_stats(self) -> dict:
        """Get current statistics."""
        pass


if __name__ == "__main__":
    async def main():
        print("=== Async Queue Processing ===\n")
        
        queue = PriorityQueue()
        metrics = MetricsTracker()
        workers = []
        
        # Start workers
        for i in range(3):
            worker = asyncio.create_task(process_worker(i, queue))
            workers.append(worker)
        
        # Produce notifications
        await produce_notifications(queue, count=10)
        
        # Wait for all to be processed
        await queue.join()
        
        # Shutdown workers
        for _ in workers:
            await queue.put(None)
        
        await asyncio.gather(*workers)
        
        # Show stats
        stats = metrics.get_stats()
        print(f"\n=== Stats ===")
        print(f"Processed: {stats['total_processed']}")
        print(f"Average time: {stats['avg_time']:.3f}s")
    
    asyncio.run(main())

