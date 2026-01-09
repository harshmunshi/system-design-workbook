# Module 5: Event-Driven Architecture

## 🎯 Learning Objectives

By the end of this module, you will:

- Understand event-driven architecture principles
- Implement message queues and pub/sub patterns
- Master async patterns for distributed systems
- Handle eventual consistency
- Design resilient, scalable systems
- Implement event sourcing patterns
- Deal with distributed system challenges

## 📦 Real-World Example: Multi-Channel Notification Service

We'll build a notification service like what powers SendGrid, Twilio, or Firebase Cloud Messaging.

### System Requirements

Our notification system needs to:

1. **Multiple channels**: Email, SMS, push notifications, webhooks
2. **High throughput**: Handle millions of notifications
3. **Reliability**: Guaranteed delivery with retries
4. **Priority queues**: Urgent vs. normal notifications
5. **Rate limiting**: Per channel, per user
6. **Status tracking**: Delivery status, failures, retries
7. **Event sourcing**: Complete audit trail

### Why This Example?

Notification services demonstrate:
- Asynchronous processing
- Message queues and workers
- Eventual consistency
- Distributed system patterns
- Real-world scalability challenges

## 🐍 Python Concepts

### 1. Async Queues

Python's asyncio provides queues for async coordination.

#### Basic Async Queue

```python
import asyncio
from asyncio import Queue

async def producer(queue: Queue):
    """Produce items."""
    for i in range(5):
        await asyncio.sleep(0.1)
        await queue.put(f"item-{i}")
        print(f"Produced: item-{i}")

async def consumer(queue: Queue):
    """Consume items."""
    while True:
        item = await queue.get()
        print(f"Consumed: {item}")
        await asyncio.sleep(0.2)
        queue.task_done()

async def main():
    queue = Queue()
    
    # Start producer and consumer
    await asyncio.gather(
        producer(queue),
        consumer(queue)
    )
    
    # Wait for all tasks to complete
    await queue.join()

asyncio.run(main())
```

#### Priority Queue

```python
import asyncio
from asyncio import PriorityQueue
from dataclasses import dataclass, field
from typing import Any

@dataclass(order=True)
class PrioritizedItem:
    """Item with priority."""
    priority: int
    item: Any = field(compare=False)

async def process_notifications():
    """Process notifications by priority."""
    queue = PriorityQueue()
    
    # Add notifications (lower number = higher priority)
    await queue.put(PrioritizedItem(1, "Urgent: Server down!"))
    await queue.put(PrioritizedItem(5, "Normal: Welcome email"))
    await queue.put(PrioritizedItem(10, "Low: Newsletter"))
    await queue.put(PrioritizedItem(1, "Urgent: Payment failed!"))
    
    # Process in priority order
    while not queue.empty():
        item = await queue.get()
        print(f"[Priority {item.priority}] {item.item}")
```

### 2. Task Management

Managing multiple async tasks efficiently.

#### Creating and Awaiting Tasks

```python
import asyncio

async def send_email(email: str, message: str):
    """Simulate sending email."""
    await asyncio.sleep(1)
    return f"Email sent to {email}"

async def send_sms(phone: str, message: str):
    """Simulate sending SMS."""
    await asyncio.sleep(0.5)
    return f"SMS sent to {phone}"

async def send_push(device_id: str, message: str):
    """Simulate push notification."""
    await asyncio.sleep(0.3)
    return f"Push sent to {device_id}"

async def send_multi_channel(user_id: str, message: str):
    """Send notification via all channels concurrently."""
    # Create tasks
    email_task = asyncio.create_task(
        send_email(f"user{user_id}@example.com", message)
    )
    sms_task = asyncio.create_task(
        send_sms(f"+1-555-{user_id}", message)
    )
    push_task = asyncio.create_task(
        send_push(f"device-{user_id}", message)
    )
    
    # Wait for all to complete
    results = await asyncio.gather(
        email_task, sms_task, push_task,
        return_exceptions=True  # Don't fail if one fails
    )
    
    return results
```

#### Task Groups (Python 3.11+)

```python
async def send_batch_notifications(users: list, message: str):
    """Send to multiple users with task group."""
    async with asyncio.TaskGroup() as group:
        for user in users:
            group.create_task(send_email(user.email, message))
    
    # All tasks completed (or exception raised)
    print("All notifications sent")
```

### 3. Background Workers

Long-running workers that process queues.

#### Worker Pool Pattern

```python
import asyncio
from asyncio import Queue
from typing import Callable

class WorkerPool:
    """Pool of workers processing a queue."""
    
    def __init__(
        self,
        num_workers: int,
        processor: Callable
    ):
        self.queue = Queue()
        self.num_workers = num_workers
        self.processor = processor
        self.workers = []
    
    async def worker(self, worker_id: int):
        """Worker that processes queue items."""
        print(f"Worker {worker_id} started")
        
        while True:
            try:
                item = await self.queue.get()
                
                if item is None:  # Shutdown signal
                    break
                
                print(f"Worker {worker_id} processing {item}")
                await self.processor(item)
                
                self.queue.task_done()
            except Exception as e:
                print(f"Worker {worker_id} error: {e}")
    
    async def start(self):
        """Start all workers."""
        self.workers = [
            asyncio.create_task(self.worker(i))
            for i in range(self.num_workers)
        ]
    
    async def submit(self, item):
        """Submit item to queue."""
        await self.queue.put(item)
    
    async def shutdown(self):
        """Gracefully shutdown workers."""
        # Send shutdown signal to each worker
        for _ in range(self.num_workers):
            await self.queue.put(None)
        
        # Wait for workers to finish
        await asyncio.gather(*self.workers)

# Usage
async def process_notification(notif):
    """Process a notification."""
    await asyncio.sleep(0.1)  # Simulate work
    print(f"Sent: {notif}")

async def main():
    pool = WorkerPool(num_workers=3, processor=process_notification)
    await pool.start()
    
    # Submit work
    for i in range(10):
        await pool.submit(f"notification-{i}")
    
    # Wait for completion
    await pool.queue.join()
    await pool.shutdown()

asyncio.run(main())
```

### 4. Message Patterns

Common patterns for message passing.

#### Pub/Sub Pattern

```python
from typing import Callable, List
import asyncio

class PubSub:
    """Simple pub/sub system."""
    
    def __init__(self):
        self.subscribers = {}
    
    def subscribe(self, topic: str, callback: Callable):
        """Subscribe to a topic."""
        if topic not in self.subscribers:
            self.subscribers[topic] = []
        self.subscribers[topic].append(callback)
    
    async def publish(self, topic: str, message: any):
        """Publish message to topic."""
        if topic not in self.subscribers:
            return
        
        # Call all subscribers concurrently
        tasks = [
            callback(message)
            for callback in self.subscribers[topic]
        ]
        await asyncio.gather(*tasks, return_exceptions=True)

# Usage
pubsub = PubSub()

async def send_email_handler(message):
    print(f"Email: {message}")
    await asyncio.sleep(0.1)

async def send_sms_handler(message):
    print(f"SMS: {message}")
    await asyncio.sleep(0.1)

async def log_handler(message):
    print(f"Log: {message}")

async def main():
    # Subscribe handlers
    pubsub.subscribe("user.registered", send_email_handler)
    pubsub.subscribe("user.registered", send_sms_handler)
    pubsub.subscribe("user.registered", log_handler)
    
    # Publish event
    await pubsub.publish("user.registered", {"user_id": 123})

asyncio.run(main())
```

## 🏗️ System Design Concepts

### Event-Driven Patterns

#### 1. **Event Sourcing**

Store all changes as sequence of events.

```python
from dataclasses import dataclass
from datetime import datetime
from typing import List
from enum import Enum

class EventType(Enum):
    """Types of events."""
    NOTIFICATION_CREATED = "notification.created"
    NOTIFICATION_SENT = "notification.sent"
    NOTIFICATION_FAILED = "notification.failed"
    NOTIFICATION_RETRIED = "notification.retried"

@dataclass
class Event:
    """Base event."""
    event_type: EventType
    timestamp: datetime
    data: dict

class EventStore:
    """Store for events."""
    
    def __init__(self):
        self.events: List[Event] = []
    
    def append(self, event: Event):
        """Append event to store."""
        self.events.append(event)
    
    def get_events(self, event_type: EventType = None) -> List[Event]:
        """Get events, optionally filtered by type."""
        if event_type is None:
            return self.events
        return [e for e in self.events if e.event_type == event_type]
    
    def rebuild_state(self, notification_id: str) -> dict:
        """Rebuild notification state from events."""
        state = {}
        
        for event in self.events:
            if event.data.get('notification_id') == notification_id:
                # Apply event to state
                if event.event_type == EventType.NOTIFICATION_CREATED:
                    state = event.data.copy()
                    state['status'] = 'created'
                elif event.event_type == EventType.NOTIFICATION_SENT:
                    state['status'] = 'sent'
                    state['sent_at'] = event.timestamp
                elif event.event_type == EventType.NOTIFICATION_FAILED:
                    state['status'] = 'failed'
                    state['error'] = event.data.get('error')
        
        return state
```

#### 2. **CQRS (Command Query Responsibility Segregation)**

Separate read and write models.

```python
# Write model - handles commands
class NotificationCommandService:
    """Service for notification commands."""
    
    def __init__(self, event_store: EventStore):
        self.event_store = event_store
    
    async def create_notification(
        self,
        recipient: str,
        channel: str,
        message: str
    ) -> str:
        """Command: Create notification."""
        notification_id = generate_id()
        
        event = Event(
            event_type=EventType.NOTIFICATION_CREATED,
            timestamp=datetime.now(),
            data={
                'notification_id': notification_id,
                'recipient': recipient,
                'channel': channel,
                'message': message
            }
        )
        
        self.event_store.append(event)
        
        # Trigger async processing
        await self.queue_for_sending(notification_id)
        
        return notification_id

# Read model - optimized for queries
class NotificationQueryService:
    """Service for notification queries."""
    
    def __init__(self, read_db):
        self.db = read_db  # Denormalized, optimized for reads
    
    async def get_notification(self, notification_id: str) -> dict:
        """Query: Get notification."""
        return await self.db.get(notification_id)
    
    async def get_user_notifications(
        self,
        user_id: str,
        status: str = None
    ) -> List[dict]:
        """Query: Get user's notifications."""
        query = {"user_id": user_id}
        if status:
            query["status"] = status
        return await self.db.find(query)
```

### Reliability Patterns

#### 1. **Retry with Exponential Backoff**

```python
import asyncio
from typing import Callable

async def retry_with_backoff(
    func: Callable,
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0
):
    """Retry function with exponential backoff."""
    for attempt in range(max_retries):
        try:
            return await func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            
            # Calculate delay: 1s, 2s, 4s, 8s, ...
            delay = min(base_delay * (2 ** attempt), max_delay)
            print(f"Attempt {attempt + 1} failed: {e}. Retrying in {delay}s...")
            await asyncio.sleep(delay)

# Usage
async def send_notification(notif_id: str):
    """Send notification with retries."""
    async def _send():
        # Might fail randomly
        if random.random() < 0.7:
            raise ConnectionError("Service unavailable")
        print(f"Sent notification {notif_id}")
    
    await retry_with_backoff(_send, max_retries=5)
```

#### 2. **Circuit Breaker**

```python
from enum import Enum
from datetime import datetime, timedelta

class CircuitState(Enum):
    CLOSED = "closed"  # Normal operation
    OPEN = "open"  # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing if recovered

class CircuitBreaker:
    """Circuit breaker pattern."""
    
    def __init__(
        self,
        failure_threshold: int = 5,
        timeout: float = 60.0,
        success_threshold: int = 2
    ):
        self.failure_threshold = failure_threshold
        self.timeout = timedelta(seconds=timeout)
        self.success_threshold = success_threshold
        
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
    
    async def call(self, func: Callable):
        """Call function through circuit breaker."""
        if self.state == CircuitState.OPEN:
            if datetime.now() - self.last_failure_time < self.timeout:
                raise CircuitBreakerOpen("Circuit breaker is open")
            else:
                # Try to recover
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
        
        try:
            result = await func()
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise
    
    def _on_success(self):
        """Handle successful call."""
        self.failure_count = 0
        
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                self.state = CircuitState.CLOSED
                self.success_count = 0
    
    def _on_failure(self):
        """Handle failed call."""
        self.failure_count += 1
        self.last_failure_time = datetime.now()
        
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
```

#### 3. **Dead Letter Queue**

```python
from asyncio import Queue

class NotificationQueue:
    """Queue with dead letter handling."""
    
    def __init__(self):
        self.main_queue = Queue()
        self.dead_letter_queue = Queue()
        self.max_retries = 3
    
    async def process(self):
        """Process items with DLQ."""
        while True:
            item, retry_count = await self.main_queue.get()
            
            try:
                await self.send_notification(item)
                print(f"Sent: {item}")
            except Exception as e:
                print(f"Failed: {item} - {e}")
                
                if retry_count < self.max_retries:
                    # Retry
                    await self.main_queue.put((item, retry_count + 1))
                else:
                    # Move to dead letter queue
                    await self.dead_letter_queue.put(item)
                    print(f"Moved to DLQ: {item}")
            
            self.main_queue.task_done()
```

## 💡 Design Trade-offs

### Messaging Systems

| System | Pros | Cons | Use Case |
|--------|------|------|----------|
| **RabbitMQ** | Feature-rich, reliable | Complex setup | Traditional messaging |
| **Apache Kafka** | High throughput, durable | Heavyweight | Event streaming |
| **Redis Streams** | Fast, simple | Less durable | Real-time processing |
| **AWS SQS** | Managed, scalable | Vendor lock-in | Cloud-native apps |

### Consistency Models

| Model | Description | Trade-offs |
|-------|-------------|------------|
| **Eventual Consistency** | Updates propagate eventually | High availability, complex logic |
| **Strong Consistency** | All replicas always consistent | Lower availability, simpler logic |
| **Causal Consistency** | Related events ordered | Balanced approach |

## 🎯 Real-World Architecture

Complete notification service:

```python
from enum import Enum
from dataclasses import dataclass
from typing import Protocol
import asyncio

class NotificationChannel(Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    WEBHOOK = "webhook"

@dataclass
class Notification:
    """Notification to send."""
    id: str
    recipient: str
    channel: NotificationChannel
    message: str
    priority: int = 5
    metadata: dict = None

class NotificationSender(Protocol):
    """Protocol for channel senders."""
    async def send(self, notification: Notification) -> bool: ...

class NotificationService:
    """Complete notification service."""
    
    def __init__(self):
        self.event_store = EventStore()
        self.queue = PriorityQueue()
        self.senders = {}
        self.circuit_breakers = {}
        self.worker_pool = None
    
    def register_sender(
        self,
        channel: NotificationChannel,
        sender: NotificationSender
    ):
        """Register a channel sender."""
        self.senders[channel] = sender
        self.circuit_breakers[channel] = CircuitBreaker()
    
    async def start(self, num_workers: int = 5):
        """Start processing workers."""
        self.worker_pool = [
            asyncio.create_task(self._worker(i))
            for i in range(num_workers)
        ]
    
    async def create_notification(
        self,
        recipient: str,
        channel: NotificationChannel,
        message: str,
        priority: int = 5
    ) -> str:
        """Create and queue notification."""
        notification_id = generate_id()
        
        # Store event
        event = Event(
            event_type=EventType.NOTIFICATION_CREATED,
            timestamp=datetime.now(),
            data={
                'notification_id': notification_id,
                'recipient': recipient,
                'channel': channel.value,
                'message': message,
                'priority': priority
            }
        )
        self.event_store.append(event)
        
        # Queue for processing
        notification = Notification(
            id=notification_id,
            recipient=recipient,
            channel=channel,
            message=message,
            priority=priority
        )
        await self.queue.put(PrioritizedItem(priority, notification))
        
        return notification_id
    
    async def _worker(self, worker_id: int):
        """Worker that processes notifications."""
        print(f"Worker {worker_id} started")
        
        while True:
            item = await self.queue.get()
            notification = item.item
            
            try:
                await self._send_with_retry(notification)
            except Exception as e:
                print(f"Worker {worker_id} failed to send {notification.id}: {e}")
                # Log failure event
                self.event_store.append(Event(
                    event_type=EventType.NOTIFICATION_FAILED,
                    timestamp=datetime.now(),
                    data={
                        'notification_id': notification.id,
                        'error': str(e)
                    }
                ))
            finally:
                self.queue.task_done()
    
    async def _send_with_retry(self, notification: Notification):
        """Send notification with circuit breaker and retry."""
        sender = self.senders.get(notification.channel)
        if not sender:
            raise ValueError(f"No sender for channel {notification.channel}")
        
        breaker = self.circuit_breakers[notification.channel]
        
        async def _send():
            success = await sender.send(notification)
            if not success:
                raise NotificationError("Send failed")
        
        # Use circuit breaker and retry
        await breaker.call(
            lambda: retry_with_backoff(_send, max_retries=3)
        )
        
        # Log success event
        self.event_store.append(Event(
            event_type=EventType.NOTIFICATION_SENT,
            timestamp=datetime.now(),
            data={'notification_id': notification.id}
        ))
```

## 🔧 Production Libraries vs. Our Implementation

### Message Queue Libraries

| Library | What It Abstracts | When to Use |
|---------|------------------|-------------|
| **[Celery](https://docs.celeryq.dev/)** | Task queue, workers, scheduling | Background jobs, distributed tasks |
| **[RQ (Redis Queue)](https://python-rq.org/)** | Simple Redis-based queue | Small to medium projects |
| **[Dramatiq](https://dramatiq.io/)** | Fast, reliable task processing | High-throughput async tasks |
| **[Huey](https://huey.readthedocs.io/)** | Lightweight task queue | Simple background tasks |
| **[arq](https://arq-docs.helpmanual.io/)** | Async task queue (asyncio) | Modern async applications |

### Message Broker Libraries

| Library | What It Abstracts | When to Use |
|---------|------------------|-------------|
| **[aio-pika](https://aio-pika.readthedocs.io/)** | RabbitMQ (async) | Complex routing, reliable messaging |
| **[aiokafka](https://aiokafka.readthedocs.io/)** | Kafka (async) | Event streaming, high throughput |
| **[redis-py](https://github.com/redis/redis-py)** | Redis pub/sub, streams | Simple pub/sub, caching |

### What These Libraries Abstract Away

**Celery provides:**
```python
from celery import Celery

# You write:
app = Celery('tasks', broker='redis://localhost')

@app.task(bind=True, max_retries=3)
def send_notification(self, user_id, message):
    try:
        # Send notification
        pass
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)

# Send task
send_notification.delay(123, "Hello!")

# Library handles:
# - Task serialization/deserialization
# - Worker pool management
# - Retry logic with exponential backoff
# - Task routing to different queues
# - Result backend storage
# - Periodic tasks (cron-like)
# - Task prioritization
# - Rate limiting
# - Monitoring (Flower)
# - Distributed locks
# - Chaining, grouping, chords
```

**Dramatiq provides:**
```python
import dramatiq

# You write:
@dramatiq.actor(max_retries=3, priority=10)
def send_email(to, subject, body):
    # Send email
    pass

# Enqueue
send_email.send(to="user@example.com", subject="Hi", body="...")

# Library handles:
# - Worker management
# - Message persistence
# - Retry with backoff
# - Dead letter queue
# - Rate limiting
# - Time limits
# - Priority queues
# - Message encryption
# - Prometheus metrics
# - Multiple brokers (RabbitMQ, Redis)
```

**aio-pika (RabbitMQ) provides:**
```python
import aio_pika

# You write:
connection = await aio_pika.connect_robust("amqp://localhost/")
channel = await connection.channel()
queue = await channel.declare_queue("tasks", durable=True)

await channel.default_exchange.publish(
    aio_pika.Message(body=b"task data"),
    routing_key="tasks"
)

# Library handles:
# - Connection management and reconnection
# - Channel pooling
# - Message acknowledgment
# - Durable queues and messages
# - Exchange types (direct, topic, fanout)
# - Routing keys and bindings
# - QoS (quality of service)
# - Publisher confirms
# - Dead letter exchanges
# - Message TTL and expiration
```

### Event Sourcing Libraries

| Library | What It Provides |
|---------|-----------------|
| **[eventsourcing](https://github.com/pyeventsourcing/eventsourcing)** | Complete event sourcing framework |
| **[axon](https://axoniq.io/)** | CQRS and event sourcing (Java, but pattern reference) |

### Service Mesh / Communication

| Tool | Purpose |
|------|---------|
| **[NATS.py](https://github.com/nats-io/nats.py)** | Cloud-native messaging |
| **[gRPC](https://grpc.io/docs/languages/python/)** | High-performance RPC |
| **[ZeroMQ](https://zeromq.org/)** | High-performance async messaging |

### What You Still Need to Handle

Even with libraries, you must design:
- **Message schemas**: What data to send
- **Idempotency**: Handle duplicate messages
- **Ordering guarantees**: When order matters
- **Error handling**: Business logic failures
- **Monitoring**: Track message flow
- **Backpressure**: Handle overload
- **Data consistency**: Eventual consistency patterns

### Example Comparison

```python
# Our implementation (~200 lines):
class WorkerPool:
    def __init__(self, num_workers, processor):
        self.queue = Queue()
        # ... manual worker management, retry logic, etc.

# Using Celery (~10 lines):
@app.task(bind=True, autoretry_for=(Exception,), 
          retry_kwargs={'max_retries': 3, 'countdown': 5})
def process_task(self, data):
    return do_work(data)

# Bonus: Distributed, monitored, tested, battle-proven!
```

### Reliability Patterns Libraries

| Library | Purpose |
|---------|---------|
| **[tenacity](https://github.com/jd/tenacity)** | Retry with various strategies |
| **[pybreaker](https://github.com/danielfm/pybreaker)** | Circuit breaker pattern |
| **[stamina](https://github.com/hynek/stamina)** | Retries with modern Python |

### When to Build vs. Use a Library

**Build your own when:**
- ✅ Learning event-driven patterns
- ✅ Very simple async needs
- ✅ No external dependencies allowed
- ✅ Educational purposes

**Use a library when:**
- ✅ Production systems
- ✅ Need reliability guarantees
- ✅ Distributed workers
- ✅ Complex routing logic
- ✅ Need monitoring/observability
- ✅ Team uses standard tools
- ✅ Time to market critical

### Popular Stack Combinations

**Microservices:**
- Celery + RabbitMQ + Redis + Flower (monitoring)

**Async Python:**
- arq + Redis + FastAPI

**Simple Background Jobs:**
- RQ + Redis + rq-dashboard

**Event Streaming:**
- Kafka + aiokafka + FastAPI

## 📚 Key Takeaways

1. **Async for scalability**: Handle many concurrent operations
2. **Queues decouple systems**: Producers and consumers independent
3. **Events provide audit trail**: Complete history of changes
4. **Reliability patterns essential**: Retries, circuit breakers, DLQ
5. **Eventual consistency**: Accept it, design for it
6. **Monitor everything**: Distributed systems are complex
7. **Use battle-tested libraries**: Focus on business logic, not queue internals

## 🚀 Next Steps

This is the final module! Head to the [exercises](exercises.md) to build your notification service!

---

!!! quote "Distributed Systems Wisdom"
    "If you can't understand it in a distributed system, you probably don't understand it in a single system either." - Distributed systems make complexity visible.

