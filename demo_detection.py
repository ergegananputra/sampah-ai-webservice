#!/usr/bin/env python3
"""
Demo script showing how to use the WebSocket manager for organik/anorganik detection
"""

import asyncio
from app.websocket_manager import websocket_manager, WebSocketResponse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def demo_detection_system():
    """Demo the detection system functionality"""
    
    print("🧪 WebSocket Detection System Demo")
    print("=" * 50)
    
    # Test WebSocketResponse validation
    print("\n1. Testing WebSocketResponse validation:")
    try:
        # Valid organik response
        organik_response = WebSocketResponse(data=0, isError=0, message="Organik detected")
        print(f"✅ Organik response: {organik_response.to_json()}")
        print(f"   Data type: {organik_response.data_type}")
        
        # Valid anorganik response
        anorganik_response = WebSocketResponse(data=1, isError=0, message="Anorganik detected")
        print(f"✅ Anorganik response: {anorganik_response.to_json()}")
        print(f"   Data type: {anorganik_response.data_type}")
        
        # Test error response
        error_response = WebSocketResponse(data=0, isError=1, message="Detection error")
        print(f"⚠️  Error response: {error_response.to_json()}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n2. Testing invalid data codes:")
    try:
        # This should fail
        invalid_response = WebSocketResponse(data=2, isError=0, message="Invalid data")
        print(f"❌ This should not print: {invalid_response.to_json()}")
    except ValueError as e:
        print(f"✅ Correctly rejected invalid data: {e}")
    
    print("\n3. Testing WebSocket manager methods:")
    
    # Test connection count
    print(f"Current connections: {websocket_manager.get_connection_count()}")
    
    # Simulate detection broadcasts (these will only work if there are connected clients)
    print("\n4. Simulated detection broadcasts:")
    print("   (Note: These will only send to connected clients)")
    
    # Simulate organik detection
    await websocket_manager.broadcast_organik("Apple core detected in camera feed")
    
    # Simulate anorganik detection  
    await websocket_manager.broadcast_anorganik("Plastic bottle detected in camera feed")
    
    # Simulate detection with confidence
    await websocket_manager.broadcast_detection_result(is_organik=True, confidence=0.89)
    await websocket_manager.broadcast_detection_result(is_organik=False, confidence=0.95)
    
    print("\n✅ Demo completed successfully!")
    print("\n💡 Tips for integration:")
    print("   - Use websocket_manager.broadcast_organik() when AI detects organic waste")
    print("   - Use websocket_manager.broadcast_anorganik() when AI detects inorganic waste")
    print("   - Use websocket_manager.broadcast_detection_result() with confidence scores")
    print("   - All methods support error flags for uncertain detections")

if __name__ == "__main__":
    asyncio.run(demo_detection_system())
