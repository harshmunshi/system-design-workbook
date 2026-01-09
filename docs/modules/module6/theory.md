# Module 6: Real-Time Messaging System Design

## 🎯 Learning Objectives

By the end of this module, you will:

- Understand WhatsApp's design philosophy and principles
- Design real-time bidirectional communication systems
- Implement WebSocket connections and message protocols
- Handle message delivery guarantees and acknowledgments
- Design for massive scale (billions of messages/day)
- Implement end-to-end encryption concepts
- Handle presence and status updates
- Design media storage and delivery

## 📦 Real-World Example: WhatsApp Messenger

We'll build a simplified version of WhatsApp, understanding the actual design decisions behind one of the world's most successful messaging apps.

### WhatsApp by the Numbers (2024)

- **2+ billion** active users worldwide
- **100+ billion** messages sent daily
- **~50 engineers** (historically lean team)
- **99.9%+** uptime
- **Erlang/Elixir** backend (highly concurrent)
- **End-to-end encryption** for all messages

### WhatsApp's Design Philosophy

#### 1. **Simplicity First**

> "We wanted to build a simple, fast, and reliable messaging app." - Jan Koum, Co-founder

**Core Principles:**
- No ads, no games, no gimmicks
- One purpose: messaging that works
- Minimal UI, maximum function
- No user accounts - just phone numbers

#### 2. **Privacy as Foundation**

**Design Decisions:**
- End-to-end encryption (Signal Protocol)
- Messages not stored on servers after delivery
- Minimal metadata collection
- Cannot read user messages (by design)

**Technical Implication:**
```python
# Server cannot decrypt messages
class Message:
    sender_id: str
    recipient_id: str
    encrypted_content: bytes  # Encrypted with recipient's public key
    # Server never sees: actual_content
```

#### 3. **Reliability Over Features**

**Priorities:**
1. Message delivery guarantee
2. Low latency
3. Works on poor networks
4. Battery efficient
5. Features come after reliability

#### 4. **Horizontal Scalability**

**Architecture Decision:** Use Erlang/FreeBSD
- Lightweight processes (millions per server)
- Built-in fault tolerance
- Hot code swapping (no downtime)
- Distributed by nature

```python
# Python equivalent conceptually:
# Each connection is a lightweight coroutine
async def handle_connection(websocket, user_id):
    # Isolated, can handle millions concurrently
    while True:
        message = await websocket.receive()
        await process_message(message)
```

## 🏗️ System Design

### High-Level Architecture

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│   Client    │◄──WS───►│   Gateway    │◄───────►│   Routing   │
│   (Mobile)  │         │   Servers    │         │   Layer     │
└─────────────┘         └──────────────┘         └─────────────┘
                               │                         │
                               │                         ▼
                               │                   ┌─────────────┐
                               │                   │  Message    │
                               │                   │  Store      │
                               │                   └─────────────┘
                               ▼
                        ┌──────────────┐
                        │   Media      │
                        │   Storage    │
                        └──────────────┘
```

### Core Components

#### 1. **Connection Management**

Each user maintains a persistent WebSocket connection:

```python
from typing import Dict
import asyncio
from websockets import WebSocketServerProtocol

class ConnectionManager:
    """Manage active WebSocket connections."""
    
    def __init__(self):
        # user_id -> websocket mapping
        self.active_connections: Dict[str, WebSocketServerProtocol] = {}
        self.user_status: Dict[str, str] = {}  # online, offline, typing
    
    async def connect(self, user_id: str, websocket: WebSocketServerProtocol):
        """Register new connection."""
        self.active_connections[user_id] = websocket
        self.user_status[user_id] = "online"
        await self.broadcast_presence(user_id, "online")
    
    async def disconnect(self, user_id: str):
        """Handle disconnection."""
        if user_id in self.active_connections:
            del self.active_connections[user_id]
            self.user_status[user_id] = "offline"
            await self.broadcast_presence(user_id, "offline")
    
    async def send_message(self, user_id: str, message: dict):
        """Send message to specific user."""
        if user_id in self.active_connections:
            websocket = self.active_connections[user_id]
            await websocket.send(json.dumps(message))
            return True
        return False  # User offline
    
    def is_online(self, user_id: str) -> bool:
        """Check if user is connected."""
        return user_id in self.active_connections
```

#### 2. **Message Protocol**

WhatsApp-style message structure:

```python
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional

class MessageType(Enum):
    """Types of messages."""
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    DOCUMENT = "document"
    LOCATION = "location"

class MessageStatus(Enum):
    """Message delivery status."""
    SENT = "sent"           # ✓  (one check)
    DELIVERED = "delivered" # ✓✓ (two checks)
    READ = "read"          # ✓✓ (blue checks)
    FAILED = "failed"

@dataclass
class Message:
    """WhatsApp-style message."""
    message_id: str
    sender_id: str
    recipient_id: str
    type: MessageType
    content: str  # Encrypted in real WhatsApp
    timestamp: datetime
    status: MessageStatus = MessageStatus.SENT
    
    # Metadata
    reply_to: Optional[str] = None  # Reply to message_id
    quoted_message: Optional[str] = None
    
    # Media (for non-text messages)
    media_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    media_size: Optional[int] = None
    
    def to_dict(self) -> dict:
        """Serialize for transmission."""
        return {
            "message_id": self.message_id,
            "sender_id": self.sender_id,
            "recipient_id": self.recipient_id,
            "type": self.type.value,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "status": self.status.value,
            "reply_to": self.reply_to,
            "media_url": self.media_url,
        }
```

#### 3. **Message Delivery Guarantees**

WhatsApp implements **at-least-once delivery**:

```python
from typing import List
import asyncio

class MessageQueue:
    """Queue for undelivered messages."""
    
    def __init__(self):
        self.pending_messages: Dict[str, List[Message]] = {}
        self.retry_counts: Dict[str, int] = {}
    
    async def enqueue(self, user_id: str, message: Message):
        """Add message to delivery queue."""
        if user_id not in self.pending_messages:
            self.pending_messages[user_id] = []
        
        self.pending_messages[user_id].append(message)
        self.retry_counts[message.message_id] = 0
    
    async def process_pending(self, user_id: str, connection_manager):
        """Deliver pending messages when user comes online."""
        if user_id not in self.pending_messages:
            return
        
        messages = self.pending_messages[user_id]
        delivered = []
        
        for message in messages:
            success = await connection_manager.send_message(user_id, message.to_dict())
            
            if success:
                delivered.append(message)
                message.status = MessageStatus.DELIVERED
            else:
                # Retry logic
                self.retry_counts[message.message_id] += 1
                if self.retry_counts[message.message_id] > 3:
                    message.status = MessageStatus.FAILED
                    delivered.append(message)
        
        # Remove delivered messages
        for msg in delivered:
            messages.remove(msg)
        
        if not messages:
            del self.pending_messages[user_id]
```

#### 4. **Acknowledgment System**

Three-tier acknowledgment (like WhatsApp's checkmarks):

```python
class AcknowledgmentHandler:
    """Handle message acknowledgments."""
    
    async def handle_sent(self, message_id: str):
        """Message sent from sender's device (✓)."""
        await self.update_status(message_id, MessageStatus.SENT)
        await self.notify_sender(message_id, "sent")
    
    async def handle_delivered(self, message_id: str, recipient_id: str):
        """Message delivered to recipient's device (✓✓)."""
        await self.update_status(message_id, MessageStatus.DELIVERED)
        await self.notify_sender(message_id, "delivered")
    
    async def handle_read(self, message_id: str, recipient_id: str):
        """Message read by recipient (blue ✓✓)."""
        await self.update_status(message_id, MessageStatus.READ)
        await self.notify_sender(message_id, "read")
    
    async def notify_sender(self, message_id: str, status: str):
        """Notify sender of status change."""
        message = await self.get_message(message_id)
        if message:
            await self.connection_manager.send_message(
                message.sender_id,
                {
                    "type": "ack",
                    "message_id": message_id,
                    "status": status,
                    "timestamp": datetime.now().isoformat()
                }
            )
```

### WhatsApp's Key Design Decisions

#### 1. **No Message History on Servers**

**Philosophy:** Privacy and simplicity

```python
class MessageStore:
    """Temporary message storage."""
    
    async def store_for_delivery(self, message: Message, ttl: int = 30):
        """
        Store message ONLY until delivered.
        TTL: 30 days max (WhatsApp's policy)
        """
        await self.redis.setex(
            f"msg:{message.message_id}",
            ttl * 24 * 3600,  # Convert days to seconds
            message.to_json()
        )
    
    async def delete_after_delivery(self, message_id: str):
        """Delete message after successful delivery."""
        await self.redis.delete(f"msg:{message_id}")
        # Message history stays ONLY on client devices
```

**Implications:**
- ✅ Better privacy
- ✅ Lower server costs
- ❌ No message search on server
- ❌ Lose messages if device lost (before backup)

#### 2. **Phone Number as Identity**

```python
class UserIdentity:
    """WhatsApp's identity model."""
    
    def __init__(self, phone_number: str):
        self.phone_number = phone_number  # Primary identifier
        self.device_id = generate_device_id()
        # No username, no email required
    
    def verify(self, verification_code: str) -> bool:
        """SMS-based verification."""
        return self.check_sms_code(self.phone_number, verification_code)
```

**Benefits:**
- Real-world identity (hard to fake)
- Automatic contact discovery
- No username conflicts
- Global uniqueness

#### 3. **Erlang for Concurrency**

Why Erlang/Elixir powers WhatsApp:

```python
# Python equivalent (conceptual):

# Problem: Handle 2 million concurrent connections
# Traditional threads: ~1GB RAM per 10K connections
# Erlang processes: ~1GB RAM per 1M processes

# Python asyncio approach (similar philosophy):
import asyncio

async def handle_user_connection(user_id: str):
    """Lightweight coroutine per user."""
    while True:
        message = await receive_message(user_id)
        await process_message(message)
        # Memory: ~few KB per coroutine
        # Can handle 100K+ concurrent on single machine

# Erlang's advantage: Even more lightweight + distributed
```

#### 4. **Last Seen Privacy**

```python
class PresenceManager:
    """Manage user presence with privacy controls."""
    
    def __init__(self):
        self.last_seen: Dict[str, datetime] = {}
        self.privacy_settings: Dict[str, str] = {}
    
    async def update_last_seen(self, user_id: str):
        """Update last seen timestamp."""
        self.last_seen[user_id] = datetime.now()
    
    async def get_last_seen(self, viewer_id: str, target_id: str) -> Optional[datetime]:
        """Get last seen respecting privacy."""
        privacy = self.privacy_settings.get(target_id, "everyone")
        
        if privacy == "nobody":
            return None
        elif privacy == "contacts":
            if not await self.are_contacts(viewer_id, target_id):
                return None
        
        return self.last_seen.get(target_id)
```

### End-to-End Encryption (Conceptual)

WhatsApp uses the Signal Protocol:

```python
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import hashes

class E2EEManager:
    """Simplified E2E encryption (Signal Protocol concept)."""
    
    def __init__(self):
        # Each user has identity key pair
        self.identity_keys: Dict[str, tuple] = {}
        # Prekeys for initial key exchange
        self.prekeys: Dict[str, list] = {}
    
    def register_user(self, user_id: str):
        """Generate keys for new user."""
        # Identity key (long-term)
        private_key = x25519.X25519PrivateKey.generate()
        public_key = private_key.public_key()
        
        self.identity_keys[user_id] = (private_key, public_key)
        
        # Prekeys (one-time use)
        self.prekeys[user_id] = [
            x25519.X25519PrivateKey.generate()
            for _ in range(100)
        ]
    
    def encrypt_message(
        self,
        sender_id: str,
        recipient_id: str,
        plaintext: str
    ) -> bytes:
        """
        Encrypt message end-to-end.
        Server NEVER sees plaintext.
        """
        # Get recipient's public key
        _, recipient_public = self.identity_keys[recipient_id]
        sender_private, _ = self.identity_keys[sender_id]
        
        # Perform key exchange
        shared_secret = sender_private.exchange(recipient_public)
        
        # Encrypt with shared secret
        ciphertext = self._encrypt_with_key(plaintext, shared_secret)
        
        return ciphertext
    
    def decrypt_message(
        self,
        recipient_id: str,
        sender_id: str,
        ciphertext: bytes
    ) -> str:
        """Decrypt message on recipient's device."""
        recipient_private, _ = self.identity_keys[recipient_id]
        _, sender_public = self.identity_keys[sender_id]
        
        # Derive same shared secret
        shared_secret = recipient_private.exchange(sender_public)
        
        # Decrypt
        plaintext = self._decrypt_with_key(ciphertext, shared_secret)
        
        return plaintext
```

**Key Properties:**
- Server cannot read messages
- Forward secrecy (new keys per session)
- Deniability (cannot prove who sent)

## 💡 Scalability Patterns

### 1. **Sharding Strategy**

```python
class UserShard:
    """Shard users across servers."""
    
    def get_shard(self, user_id: str, num_shards: int = 100) -> int:
        """Consistent hashing for user assignment."""
        return int(hashlib.sha256(user_id.encode()).hexdigest(), 16) % num_shards
    
    def get_server(self, user_id: str) -> str:
        """Map user to WebSocket server."""
        shard = self.get_shard(user_id)
        return f"ws-server-{shard}.whatsapp.net"
```

### 2. **Message Routing**

```python
class MessageRouter:
    """Route messages between shards."""
    
    async def route_message(self, message: Message):
        """Send message to correct server."""
        # Find recipient's server
        recipient_shard = self.get_shard(message.recipient_id)
        recipient_server = self.servers[recipient_shard]
        
        # Route through message bus
        await self.message_bus.publish(
            channel=f"shard-{recipient_shard}",
            message=message.to_dict()
        )
```

### 3. **Media Handling**

```python
class MediaHandler:
    """Handle media uploads/downloads."""
    
    async def upload_media(
        self,
        user_id: str,
        media_type: str,
        data: bytes
    ) -> str:
        """
        Upload to CDN, return URL.
        WhatsApp compresses media aggressively.
        """
        # Compress based on type
        compressed = await self.compress_media(media_type, data)
        
        # Generate unique ID
        media_id = generate_id()
        
        # Upload to CDN (S3, CloudFront, etc.)
        url = await self.cdn.upload(
            key=f"media/{media_id}",
            data=compressed,
            content_type=media_type
        )
        
        # Store metadata
        await self.db.store_media_metadata({
            "media_id": media_id,
            "uploader": user_id,
            "type": media_type,
            "size": len(compressed),
            "url": url
        })
        
        return url
```

## 📚 Key Takeaways

1. **Simplicity wins**: One thing done extremely well
2. **Privacy by design**: Architecture enforces privacy, not just policy
3. **Reliability > Features**: Message delivery is paramount
4. **Choose the right tool**: Erlang for massive concurrency
5. **Scale horizontally**: Stateless servers, shard by user
6. **Encrypt everything**: E2E encryption protects users
7. **Minimize server storage**: Keep messages on clients
8. **Phone numbers work**: Real identity, no fake accounts

## 🚀 Next Steps

Ready to build? Head to the [exercises](exercises.md) to implement your own messaging system!

---

!!! quote "WhatsApp Philosophy"
    "No Ads, No Games, No Gimmicks." - WhatsApp's original motto
    
    Sometimes the best design is knowing what NOT to build.

