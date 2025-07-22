from fastapi import WebSocket, WebSocketDisconnect
import json
import asyncio
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)

class WebSocketResponse:
    """Class to structure WebSocket response"""
    def __init__(self, data: int = 0, isError: int = 0, message: str = ""):
        # Validate data range (0=neutral, 1=organik, 2=anorganik)
        if data not in [0, 1, 2]:
            raise ValueError("data must be 0 (neutral), 1 (organik), or 2 (anorganik)")
        
        # Validate isError range (0, 1)
        if isError not in [0, 1]:
            raise ValueError("isError must be 0 or 1")
        
        self.data = data
        self.isError = isError
        self.message = str(message)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "data": self.data,
            "isError": self.isError,
            "message": self.message
        }
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict())
    
    @property
    def data_type(self) -> str:
        """Get human-readable data type"""
        data_types = {
            0: "neutral",
            1: "organik", 
            2: "anorganik"
        }
        return data_types.get(self.data, "unknown")

class WebSocketManager:
    """Manager for WebSocket connections"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Accept a WebSocket connection and add to active connections"""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket from active connections"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def send_personal_message(self, websocket: WebSocket, response: WebSocketResponse):
        """Send message to a specific WebSocket"""
        try:
            await websocket.send_text(response.to_json())
        except Exception as e:
            logger.error(f"Error sending personal message: {str(e)}")
            self.disconnect(websocket)
    
    async def broadcast(self, response: WebSocketResponse):
        """Send message to all connected WebSockets"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(response.to_json())
            except Exception as e:
                logger.error(f"Error broadcasting message: {str(e)}")
                disconnected.append(connection)
        
        # Remove disconnected connections
        for connection in disconnected:
            self.disconnect(connection)
    
    async def send_status_update(self, status_code: int, message: str, is_error: bool = False):
        """Send status update to all connections"""
        response = WebSocketResponse(
            data=status_code,
            isError=1 if is_error else 0,
            message=message
        )
        await self.broadcast(response)
    
    def get_connection_count(self) -> int:
        """Get number of active connections"""
        return len(self.active_connections)
    
    async def broadcast_organik(self, message: str = "Detected: Organik waste", is_error: bool = False):
        """Broadcast organik detection result"""
        response = WebSocketResponse(
            data=1,  # 1 = organik
            isError=1 if is_error else 0,
            message=message
        )
        await self.broadcast(response)
        logger.info(f"Broadcast organik: {message}")
    
    async def broadcast_anorganik(self, message: str = "Detected: Anorganik waste", is_error: bool = False):
        """Broadcast anorganik detection result"""
        response = WebSocketResponse(
            data=2,  # 2 = anorganik
            isError=1 if is_error else 0,
            message=message
        )
        await self.broadcast(response)
        logger.info(f"Broadcast anorganik: {message}")
    
    async def broadcast_detection_result(self, is_organik: bool, confidence: float | None = None, is_error: bool = False):
        """Broadcast waste detection result with confidence"""
        data_type = "organik" if is_organik else "anorganik"
        confidence_text = f" (confidence: {confidence:.2%})" if confidence else ""
        message = f"Detected: {data_type} waste{confidence_text}"
        
        response = WebSocketResponse(
            data=1 if is_organik else 2,  # 1=organik, 2=anorganik
            isError=1 if is_error else 0,
            message=message
        )
        await self.broadcast(response)
        logger.info(f"Broadcast detection: {data_type}{confidence_text}")
    
    async def broadcast_neutral(self, message: str = "System message", is_error: bool = False):
        """Broadcast neutral/general message"""
        response = WebSocketResponse(
            data=0,  # 0 = neutral
            isError=1 if is_error else 0,
            message=message
        )
        await self.broadcast(response)
        logger.info(f"Broadcast neutral: {message}")

# Global WebSocket manager instance
websocket_manager = WebSocketManager()
