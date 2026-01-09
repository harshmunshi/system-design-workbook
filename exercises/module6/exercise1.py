"""
Exercise 1: WebSocket Connection Management

Implement connection management for a real-time messaging system.
Learn about WebSocket handling, presence management, and concurrent connections.
"""

import asyncio
from typing import Dict, Set, Optional
from datetime import datetime
import json


# TODO: Implement ConnectionManager
class ConnectionManager:
    """
    Manage active WebSocket connections.
    
    Methods to implement:
        - connect(user_id, websocket)
        - disconnect(user_id)
        - send_message(user_id, message)
        - is_online(user_id)
        - get_online_users()
    """
    
    def __init__(self):
        # TODO: Initialize storage for connections
        pass
    
    async def connect(self, user_id: str, websocket):
        """Register new WebSocket connection."""
        pass
    
    async def disconnect(self, user_id: str):
        """Handle disconnection."""
        pass
    
    async def send_message(self, user_id: str, message: dict) -> bool:
        """Send message to specific user. Returns True if delivered."""
        pass
    
    def is_online(self, user_id: str) -> bool:
        """Check if user is currently connected."""
        pass
    
    def get_online_users(self) -> Set[str]:
        """Get set of all online user IDs."""
        pass


# TODO: Implement PresenceManager
class PresenceManager:
    """
    Track user presence and status.
    
    Methods to implement:
        - set_online(user_id)
        - set_offline(user_id)
        - set_typing(user_id, recipient_id)
        - stop_typing(user_id, recipient_id)
        - get_last_seen(user_id)
        - set_privacy(user_id, setting)
    """
    
    def __init__(self):
        # TODO: Initialize storage for presence data
        pass
    
    async def set_online(self, user_id: str):
        """Mark user as online."""
        pass
    
    async def set_offline(self, user_id: str):
        """Mark user as offline and update last seen."""
        pass
    
    async def set_typing(self, user_id: str, chat_with: str):
        """User is typing to someone."""
        pass
    
    async def stop_typing(self, user_id: str, chat_with: str):
        """User stopped typing."""
        pass
    
    def get_last_seen(self, user_id: str) -> Optional[datetime]:
        """Get last seen timestamp."""
        pass


if __name__ == "__main__":
    # Test your implementation
    async def test_connection_manager():
        manager = ConnectionManager()
        
        # Simulate connections (using None as placeholder for websocket)
        await manager.connect("user1", None)
        await manager.connect("user2", None)
        
        print(f"User1 online: {manager.is_online('user1')}")
        print(f"Online users: {manager.get_online_users()}")
        
        await manager.disconnect("user1")
        print(f"User1 online after disconnect: {manager.is_online('user1')}")
    
    asyncio.run(test_connection_manager())

