# Module 5: Exercises

Build a production-ready notification service with event-driven architecture!

## 🎯 Exercise Overview

Build a complete notification system:

1. **Exercise 1**: Async queues and workers
2. **Exercise 2**: Pub/Sub system
3. **Exercise 3**: Reliability patterns (retry, circuit breaker)
4. **Exercise 4**: Complete notification service

## 📁 Setup

```bash
cd exercises/module5
```

## Exercise 1: Async Queues and Workers

**File**: `exercises/module5/exercise1.py`

### Requirements

Implement async queue processing:

1. **Producer** coroutine
   - Generate notifications
   - Add to queue with different priorities
   - Rate-limited production

2. **Worker** pool
   - Multiple workers processing concurrently
   - Each worker processes one notification at a time
   - Graceful shutdown

3. **PriorityQueue** usage
   - High priority notifications processed first
   - Use dataclass with ordering

4. **Metrics tracking**
   - Count processed notifications
   - Track processing time
   - Monitor queue depth

### Example Usage

```python
async def main():
    queue = PriorityQueue()
    workers = []
    
    # Start workers
    for i in range(3):
        worker = asyncio.create_task(process_worker(i, queue))
        workers.append(worker)
    
    # Produce notifications
    await produce_notifications(queue, count=10)
    
    # Wait for completion
    await queue.join()
    
    # Shutdown workers
    for _ in workers:
        await queue.put(None)
    await asyncio.gather(*workers)

asyncio.run(main())
```

---

## Exercise 2: Pub/Sub System

**File**: `exercises/module5/exercise2.py`

### Requirements

Implement a pub/sub message broker:

1. **PubSubBroker** class
   - `subscribe(topic, callback)` - subscribe to topic
   - `unsubscribe(topic, callback)` - unsubscribe
   - `publish(topic, message)` - async publish to all subscribers
   - Support wildcards in topics (e.g., "user.*")

2. **Event types**
   - UserRegisteredEvent
   - OrderPlacedEvent
   - PaymentProcessedEvent
   - NotificationSentEvent

3. **Multiple subscribers**
   - Email handler
   - SMS handler
   - Analytics handler
   - Logging handler

4. **Error handling**
   - If one subscriber fails, others continue
   - Log failures
   - Don't block on slow subscribers

### Example Usage

```python
broker = PubSubBroker()

# Subscribe handlers
async def send_welcome_email(event):
    print(f"Sending welcome email to {event['email']}")
    await asyncio.sleep(0.1)

async def send_welcome_sms(event):
    print(f"Sending welcome SMS to {event['phone']}")
    await asyncio.sleep(0.1)

async def log_registration(event):
    print(f"User registered: {event['user_id']}")

broker.subscribe("user.registered", send_welcome_email)
broker.subscribe("user.registered", send_welcome_sms)
broker.subscribe("user.*", log_registration)  # Wildcard

# Publish event
await broker.publish("user.registered", {
    "user_id": "123",
    "email": "user@example.com",
    "phone": "+1234567890"
})
```

---

## Exercise 3: Reliability Patterns

**File**: `exercises/module5/exercise3.py`

### Requirements

Implement reliability patterns:

1. **RetryPolicy** class
   - Exponential backoff
   - Maximum retries
   - Configurable delays
   - Decorator: `@retry(max_attempts=3, backoff=2.0)`

2. **CircuitBreaker** class
   - States: CLOSED, OPEN, HALF_OPEN
   - Failure threshold
   - Timeout before retry
   - Success threshold for recovery
   - Decorator: `@circuit_breaker(threshold=5, timeout=60)`

3. **DeadLetterQueue**
   - Store failed messages
   - Retry from DLQ
   - Manual inspection and reprocessing
   - Expiration policy

4. **Integration**
   - Combine retry + circuit breaker
   - Failing service simulation
   - Recovery scenarios

### Example Usage

```python
# Simulate unreliable service
failure_count = 0

async def unreliable_service(data):
    """Fails sometimes."""
    global failure_count
    failure_count += 1
    
    if failure_count % 3 != 0:
        raise ConnectionError("Service unavailable")
    
    return f"Processed: {data}"

# Use with retry
@retry(max_attempts=5, backoff=1.0)
async def send_with_retry(data):
    return await unreliable_service(data)

# Use with circuit breaker
breaker = CircuitBreaker(threshold=3, timeout=5)

async def send_with_breaker(data):
    return await breaker.call(lambda: unreliable_service(data))

# Use with DLQ
dlq = DeadLetterQueue()

async def process_with_dlq(data):
    try:
        result = await send_with_retry(data)
        return result
    except Exception as e:
        await dlq.add(data, error=str(e))
        raise
```

---

## Exercise 4: Complete Notification Service

**File**: `exercises/module5/exercise4.py`

### Requirements

Build the complete system:

1. **NotificationService** class
   - Multiple channels (Email, SMS, Push, Webhook)
   - Priority queue
   - Worker pool
   - Event sourcing
   - Pub/sub for status updates

2. **Channel implementations**
   - `EmailSender` - async email sending
   - `SMSSender` - async SMS sending
   - `PushSender` - async push notifications
   - `WebhookSender` - async HTTP webhooks
   - Each with rate limiting and circuit breakers

3. **Event sourcing**
   - Store all notification events
   - Event types: Created, Queued, Sent, Failed, Retried
   - Rebuild notification state from events
   - Query event history

4. **Status tracking**
   - Real-time status updates
   - Delivery confirmations
   - Failure reasons
   - Retry history

5. **API methods**
   - `create_notification(recipient, channel, message, priority)` - async
   - `get_status(notification_id)` - current status
   - `get_history(notification_id)` - full event history
   - `retry_failed(notification_id)` - manual retry
   - `get_stats()` - system statistics

### Architecture

```python
class NotificationService:
    """Production-ready notification service."""
    
    def __init__(self, config: dict):
        self.event_store = EventStore()
        self.queue = PriorityQueue()
        self.pub_sub = PubSubBroker()
        self.senders = {}
        self.circuit_breakers = {}
        self.workers = []
        
        self._setup_senders(config)
    
    def _setup_senders(self, config):
        """Initialize channel senders."""
        self.senders[Channel.EMAIL] = EmailSender(config['email'])
        self.senders[Channel.SMS] = SMSSender(config['sms'])
        # ... etc
        
        # Circuit breaker for each
        for channel in Channel:
            self.circuit_breakers[channel] = CircuitBreaker(
                threshold=5,
                timeout=60
            )
    
    async def start(self, num_workers: int = 5):
        """Start the service."""
        for i in range(num_workers):
            worker = asyncio.create_task(self._worker(i))
            self.workers.append(worker)
    
    async def create_notification(
        self,
        recipient: str,
        channel: Channel,
        message: str,
        priority: int = 5,
        metadata: dict = None
    ) -> str:
        """Create and queue notification."""
        # Implementation
        pass
    
    async def _worker(self, worker_id: int):
        """Worker processing loop."""
        # Implementation
        pass
    
    async def _send_with_reliability(
        self,
        notification: Notification
    ):
        """Send with retry and circuit breaker."""
        # Implementation
        pass
```

### Example Usage

```python
# Configure service
config = {
    'email': {'api_key': 'xxx', 'rate_limit': 100},
    'sms': {'api_key': 'yyy', 'rate_limit': 10},
    'push': {'api_key': 'zzz', 'rate_limit': 1000}
}

service = NotificationService(config)

# Start workers
await service.start(num_workers=5)

# Subscribe to status updates
async def on_notification_sent(event):
    print(f"Notification {event['id']} sent successfully")

service.pub_sub.subscribe("notification.sent", on_notification_sent)

# Send notifications
notification_id = await service.create_notification(
    recipient="user@example.com",
    channel=Channel.EMAIL,
    message="Welcome to our service!",
    priority=1,  # High priority
    metadata={"campaign": "welcome_series"}
)

print(f"Created notification: {notification_id}")

# Check status
status = await service.get_status(notification_id)
print(f"Status: {status}")

# Get full history
history = await service.get_history(notification_id)
for event in history:
    print(f"{event.timestamp}: {event.event_type} - {event.data}")

# Get system stats
stats = await service.get_stats()
print(f"Total sent: {stats['total_sent']}")
print(f"Failed: {stats['total_failed']}")
print(f"Queue depth: {stats['queue_depth']}")
print(f"Success rate: {stats['success_rate']:.2%}")
```

### Load Testing

```python
async def load_test():
    """Test system under load."""
    service = NotificationService(config)
    await service.start(num_workers=10)
    
    # Create 10,000 notifications concurrently
    tasks = []
    for i in range(10000):
        task = service.create_notification(
            recipient=f"user{i}@example.com",
            channel=Channel.EMAIL,
            message=f"Message {i}",
            priority=random.randint(1, 10)
        )
        tasks.append(task)
    
    start = time.time()
    notification_ids = await asyncio.gather(*tasks)
    end = time.time()
    
    print(f"Created {len(notification_ids)} notifications in {end-start:.2f}s")
    
    # Wait for processing
    await service.queue.join()
    
    # Get stats
    stats = await service.get_stats()
    print(f"Success rate: {stats['success_rate']:.2%}")
    print(f"Average latency: {stats['avg_latency']:.3f}s")
```

---

## 🎯 Challenge Extensions

### Challenge 1: Batch Processing
Batch notifications for efficiency:
- Batch emails for same recipient
- Bulk SMS sending
- Reduce API calls

### Challenge 2: Scheduling
Schedule notifications for future:
- Scheduled delivery time
- Recurring notifications
- Time zone handling

### Challenge 3: Template System
Message templates:
- Template storage and rendering
- Variable substitution
- Multi-language support

### Challenge 4: Webhooks with Retries
Reliable webhook delivery:
- Exponential backoff
- Signature verification
- Delivery confirmation

### Challenge 5: Distributed Workers
Scale across multiple machines:
- Shared queue (Redis/RabbitMQ)
- Worker coordination
- Failover handling

## ✅ Checklist

Congratulations on completing the workbook! You should now be able to:

- [ ] Design async systems with queues
- [ ] Implement pub/sub patterns
- [ ] Handle failures gracefully
- [ ] Use circuit breakers
- [ ] Implement event sourcing
- [ ] Build reliable distributed systems
- [ ] Monitor and debug async code
- [ ] Scale with worker pools
- [ ] Handle eventual consistency
- [ ] Design production-ready systems

## 🎓 What's Next?

You've completed the System Design Workbook! Here are next steps:

### Continue Learning
- **Distributed Systems**: Study consensus algorithms (Raft, Paxos)
- **Microservices**: Break systems into services
- **Observability**: Metrics, logging, tracing
- **Infrastructure**: Kubernetes, Docker, Cloud platforms

### Build Projects
Apply what you've learned:
1. URL shortener with analytics
2. E-commerce platform
3. Chat application
4. Task queue system
5. API gateway

### Contribute
Help improve this workbook:
- Add exercises
- Improve documentation
- Share your solutions
- Report issues

---

!!! success "Congratulations!"
    You've completed all 5 modules of the System Design Workbook! You now have the knowledge to design and build scalable, reliable systems. Keep practicing and building!

!!! quote "Final Wisdom"
    "The best way to learn system design is to build systems. Start small, iterate often, and don't be afraid to make mistakes. Every failure is a lesson in disguise."

