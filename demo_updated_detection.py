#!/usr/bin/env python3
"""
Demo for the updated WebSocket system with new data codes:
- 0: Neutral (for errors, general messages)
- 1: Organik 
- 2: Anorganik
"""

import asyncio
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from app.websocket_manager import WebSocketResponse, websocket_manager

def demo_websocket_responses():
    """Demo the new WebSocket response structure"""
    print("🧪 WebSocket Detection System Demo (Updated)")
    print("=" * 50)
    
    print("\n1. Testing WebSocketResponse validation:")
    
    try:
        # Test neutral response
        neutral = WebSocketResponse(data=0, isError=0, message="System ready")
        print(f"✅ Neutral response: {neutral.to_json()}")
        print(f"   Data type: {neutral.data_type}")
        
        # Test organik response
        organik = WebSocketResponse(data=1, isError=0, message="Organik detected")
        print(f"✅ Organik response: {organik.to_json()}")
        print(f"   Data type: {organik.data_type}")
        
        # Test anorganik response
        anorganik = WebSocketResponse(data=2, isError=0, message="Anorganik detected")
        print(f"✅ Anorganik response: {anorganik.to_json()}")
        print(f"   Data type: {anorganik.data_type}")
        
        # Test error response
        error = WebSocketResponse(data=0, isError=1, message="Detection error")
        print(f"⚠️  Error response: {error.to_json()}")
        
    except Exception as e:
        print(f"❌ Error creating response: {e}")
    
    print("\n2. Testing invalid data codes:")
    try:
        invalid = WebSocketResponse(data=3, isError=0, message="Invalid")
        print(f"❌ Should not reach here: {invalid.to_json()}")
    except ValueError as e:
        print(f"✅ Correctly rejected invalid data: {e}")
    
    print("\n3. Testing WebSocket manager methods:")
    print(f"Current connections: {websocket_manager.get_connection_count()}")
    
    return True

async def demo_broadcast_methods():
    """Demo the broadcast methods"""
    print("\n4. Simulated detection broadcasts:")
    print("   (Note: These will only send to connected clients)")
    
    # Test organik broadcast
    await websocket_manager.broadcast_organik("Apple core detected in camera feed")
    
    # Test anorganik broadcast
    await websocket_manager.broadcast_anorganik("Plastic bottle detected in camera feed")
    
    # Test detection with confidence
    await websocket_manager.broadcast_detection_result(True, 0.89)  # Organik with 89% confidence
    await websocket_manager.broadcast_detection_result(False, 0.95)  # Anorganik with 95% confidence
    
    # Test neutral broadcast
    await websocket_manager.broadcast_neutral("System initialized successfully")
    await websocket_manager.broadcast_neutral("Camera feed interrupted", is_error=True)

def show_integration_examples():
    """Show integration examples for AI model"""
    print("\n💡 Tips for AI integration:")
    print("   - Use data=0 for general system messages and errors")
    print("   - Use data=1 when AI detects organic waste")
    print("   - Use data=2 when AI detects inorganic waste")
    print("   - Use isError=1 for uncertain/failed detections")
    print("\n🔧 Example API usage:")
    print("""
    # For AI model integration:
    from app.websocket_manager import websocket_manager
    
    # When AI detects organik waste
    await websocket_manager.broadcast_organik("Banana peel detected")
    
    # When AI detects anorganik waste
    await websocket_manager.broadcast_anorganik("Plastic bottle detected")
    
    # With confidence scores
    await websocket_manager.broadcast_detection_result(
        is_organik=True, 
        confidence=0.92
    )
    
    # For system messages/errors
    await websocket_manager.broadcast_neutral("System starting...")
    await websocket_manager.broadcast_neutral("Model loading failed", is_error=True)
    """)

async def main():
    """Run the complete demo"""
    try:
        # Run synchronous demo
        demo_websocket_responses()
        
        # Run async demo
        await demo_broadcast_methods()
        
        # Show integration examples
        show_integration_examples()
        
        print("\n✅ Demo completed successfully!")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    asyncio.run(main())
