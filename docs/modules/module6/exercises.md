# Module 6: Exercises

Build a real-time messaging system inspired by WhatsApp's architecture!

## 🎯 Exercise Overview

Progressive exercises to build a messaging system:

1. **Exercise 1**: WebSocket connection management
2. **Exercise 2**: Message protocol and delivery
3. **Exercise 3**: Acknowledgments and status updates
4. **Exercise 4**: Complete messaging system with encryption

## 📁 Setup

```bash
cd exercises/module6
```

## Exercise 1: WebSocket Connection Management

**File**: `exercises/module6/exercise1.py`

### Requirements

Implement WebSocket connection management:

1. **ConnectionManager** class
   - `connect(user_id, websocket)` - register new connection
   - `disconnect(user_id)` - handle disconnection
   - `send_message(user_id, message)` - send to specific user
   - `is_online(user_id)` - check online status
   - `get_online_users()` - list all online users

2. **PresenceManager** class
   - Track online/offline status
   - Track "typing..." indicators
   - Track "last seen" timestamps
   - Privacy controls (everyone/contacts/nobody)

3. **WebSocket handler**
   - Accept incoming connections
   - Handle ping/pong for keepalive
   - Handle clean disconnections
   - Handle unexpected disconnections

### Example Usage

```python
import asyncio
import websockets

manager = ConnectionManager()

async def handler(websocket, path):
    """Handle WebSocket connection."""
    user_id = await authenticate(websocket)
    
    await manager.connect(user_id, websocket)
    
    try:
        async for message in websocket:
            await process_message(user_id, message)
    finally:
        await manager.disconnect(user_id)

# Start server
start_server = websockets.serve(handler, "localhost", 8765)
asyncio.get_event_loop().run_until_complete(start_server)
```

---

## Exercise 2: Message Protocol and Delivery

**File**: `exercises/module6/exercise2.py`

### Requirements

Implement the messaging protocol:

1. **Message** dataclass
   - message_id, sender_id, recipient_id
   - type (text, image, video, etc.)
   - content, timestamp
   - status (sent, delivered, read)
   - reply_to (for replies)
   - media_url (for media messages)

2. **MessageQueue** class
   - Store undelivered messages
   - Retry delivery when user comes online
   - Handle delivery failures
   - Implement backoff strategy

3. **MessageRouter** class
   - Route messages between users
   - Handle sharding (user on different server)
   - Queue if recipient offline
   - Return delivery confirmation

### Message Protocol

```python
# Text message
{
    "type": "message",
    "message_id": "msg-12345",
    "sender_id": "+1234567890",
    "recipient_id": "+0987654321",
    "content": "Hello!",
    "timestamp": "2024-01-09T12:00:00Z",
    "message_type": "text"
}

# Media message
{
    "type": "message",
    "message_id": "msg-12346",
    "sender_id": "+1234567890",
    "recipient_id": "+0987654321",
    "content": "Check this out!",
    "message_type": "image",
    "media_url": "https://cdn.example.com/image.jpg",
    "thumbnail_url": "https://cdn.example.com/thumb.jpg",
    "timestamp": "2024-01-09T12:00:00Z"
}
```

### Business Rules

- Messages queued if recipient offline
- Maximum 30 days retention for undelivered
- Retry up to 3 times
- Exponential backoff for retries

### Example Usage

```python
# Send message
message = Message(
    message_id=generate_id(),
    sender_id="+1234567890",
    recipient_id="+0987654321",
    type=MessageType.TEXT,
    content="Hello!",
    timestamp=datetime.now()
)

router = MessageRouter(connection_manager, message_queue)
success = await router.send_message(message)

if not success:
    # User offline, message queued
    await message_queue.enqueue(message.recipient_id, message)
```

---

## Exercise 3: Acknowledgments and Status

**File**: `exercises/module6/exercise3.py`

### Requirements

Implement WhatsApp-style three-tier acknowledgment:

1. **AcknowledgmentHandler** class
   - `mark_sent(message_id)` - ✓ single check
   - `mark_delivered(message_id)` - ✓✓ double check
   - `mark_read(message_id)` - ✓✓ blue checks
   - Notify sender of status changes

2. **StatusTracker** class
   - Track message status in database
   - Update status atomically
   - Query status by message_id
   - Get all unread messages for user

3. **Read receipts**
   - Optional (privacy setting)
   - Batch read receipts
   - Mark conversation as read

### Status Flow

```
Sender Device → Server → Recipient Device
     ✓              ✓✓           ✓✓(blue)
   sent        delivered         read
```

### Example Usage

```python
ack_handler = AcknowledgmentHandler(connection_manager)

# Message sent from sender's device
await ack_handler.mark_sent(message_id)
# → Sender sees ✓

# Message delivered to recipient's device  
await ack_handler.mark_delivered(message_id, recipient_id)
# → Sender sees ✓✓

# Message opened by recipient
await ack_handler.mark_read(message_id, recipient_id)
# → Sender sees ✓✓ in blue (if read receipts enabled)
```

---

## Exercise 4: Complete Messaging System

**File**: `exercises/module6/exercise4.py`

### Requirements

Build the complete system:

1. **MessagingService** class
   - Combines all components
   - WebSocket server
   - Message routing
   - Acknowledgments
   - Presence management
   - Media handling

2. **End-to-end encryption (simplified)**
   - Key exchange
   - Message encryption/decryption
   - Server cannot read messages

3. **Group chat support**
   - Create group
   - Add/remove members
   - Group messaging
   - Admin controls

4. **Media handling**
   - Upload media to storage
   - Generate thumbnails
   - Compress images/videos
   - CDN URL generation

### Architecture

```python
class MessagingService:
    """Complete WhatsApp-like messaging service."""
    
    def __init__(self, config: dict):
        self.connection_manager = ConnectionManager()
        self.presence_manager = PresenceManager()
        self.message_queue = MessageQueue()
        self.message_router = MessageRouter()
        self.ack_handler = AcknowledgmentHandler()
        self.media_handler = MediaHandler()
        self.encryption = E2EEManager()
    
    async def start(self, host: str = "0.0.0.0", port: int = 8765):
        """Start WebSocket server."""
        async with websockets.serve(self.handle_connection, host, port):
            await asyncio.Future()  # Run forever
    
    async def handle_connection(self, websocket, path):
        """Handle new WebSocket connection."""
        # Authenticate
        user_id = await self.authenticate(websocket)
        
        # Register connection
        await self.connection_manager.connect(user_id, websocket)
        
        # Deliver pending messages
        await self.message_queue.process_pending(user_id)
        
        # Update presence
        await self.presence_manager.set_online(user_id)
        
        try:
            # Message loop
            async for raw_message in websocket:
                await self.process_message(user_id, raw_message)
        finally:
            await self.cleanup_connection(user_id)
    
    async def process_message(self, sender_id: str, raw_message: str):
        """Process incoming message."""
        data = json.loads(raw_message)
        msg_type = data.get("type")
        
        if msg_type == "message":
            await self.handle_text_message(sender_id, data)
        elif msg_type == "ack":
            await self.handle_acknowledgment(sender_id, data)
        elif msg_type == "typing":
            await self.handle_typing_indicator(sender_id, data)
        elif msg_type == "media":
            await self.handle_media_message(sender_id, data)
```

### Features to Implement

**Core Messaging:**
- [x] Text messages
- [x] Message delivery
- [x] Acknowledgments (✓, ✓✓, read)
- [x] Offline message queue

**Presence:**
- [x] Online/offline status
- [x] Last seen timestamp
- [x] Typing indicators
- [x] Privacy controls

**Media:**
- [x] Image messages
- [x] Video messages
- [x] Voice messages
- [x] Document sharing
- [x] Thumbnail generation

**Advanced:**
- [x] End-to-end encryption
- [x] Group chats
- [x] Message replies
- [x] Message forwarding
- [x] Message deletion

### Load Testing

```python
async def load_test():
    """Test with multiple concurrent users."""
    
    # Connect 1000 users
    tasks = []
    for i in range(1000):
        task = asyncio.create_task(
            connect_user(f"+1{i:010d}")
        )
        tasks.append(task)
    
    await asyncio.gather(*tasks)
    
    # Each user sends 10 messages
    message_tasks = []
    for i in range(1000):
        for j in range(10):
            task = send_message(
                sender=f"+1{i:010d}",
                recipient=f"+1{(i+1)%1000:010d}",
                content=f"Message {j}"
            )
            message_tasks.append(task)
    
    await asyncio.gather(*message_tasks)
    
    # Verify delivery
    stats = await get_system_stats()
    print(f"Messages sent: {stats['total_sent']}")
    print(f"Messages delivered: {stats['total_delivered']}")
    print(f"Success rate: {stats['success_rate']:.2%}")
```

---

## 🎯 Challenge Extensions

### Challenge 1: Voice/Video Calls
Implement WebRTC-based calling:
- Peer-to-peer connection
- Signaling server
- STUN/TURN servers
- Call status (ringing, connected, ended)

### Challenge 2: Stories/Status
WhatsApp status feature:
- 24-hour expiry
- View count
- Privacy controls
- Media stories

### Challenge 3: Message Search
Full-text search:
- Search message history
- Search by contact
- Search by date range
- Highlight matches

### Challenge 4: Backup & Restore
Message backup:
- Encrypt backup
- Upload to cloud
- Restore on new device
- Incremental backups

### Challenge 5: Multi-Device Support
WhatsApp Web equivalent:
- QR code pairing
- Message sync across devices
- Separate encryption keys
- Device management

## ✅ Checklist

Before completing this module:

- [ ] Implement WebSocket connection management
- [ ] Handle message routing and delivery
- [ ] Implement three-tier acknowledgments
- [ ] Track online/offline presence
- [ ] Handle typing indicators
- [ ] Implement message queueing for offline users
- [ ] Add media message support
- [ ] Implement basic E2E encryption
- [ ] Handle group chats
- [ ] Load test with 1000+ concurrent users

## 🎓 What You've Learned

Congratulations! You've completed all 6 modules and learned:

- **Module 1**: Data modeling and validation
- **Module 2**: API design and service communication
- **Module 3**: Caching and performance optimization
- **Module 4**: Database design and persistence
- **Module 5**: Event-driven architecture
- **Module 6**: Real-time messaging systems

You now have the skills to design and build production-scale distributed systems!

---

!!! success "Course Complete!"
    You've finished the System Design Workbook! 🎉
    
    **Next Steps:**
    - Build your own projects
    - Contribute to open source
    - Share your learnings
    - Keep practicing!

!!! quote "Final Wisdom"
    "The best system design is one that solves real problems simply and scales when needed. Always start simple, measure, and iterate." 
    
    - Inspired by WhatsApp's philosophy

