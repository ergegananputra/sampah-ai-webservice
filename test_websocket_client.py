#!/usr/bin/env python3
"""
WebSocket client example for testing the WebSocket endpoint
"""

import asyncio
import websockets
import json
import logging
from typing import Dict, Any

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebSocketClient:
    def __init__(self, uri: str = "ws://localhost:8080/v1/websocket"):
        self.uri = uri
        self.websocket = None
    
    async def connect(self):
        """Connect to WebSocket server"""
        try:
            self.websocket = await websockets.connect(self.uri)
            logger.info(f"Connected to {self.uri}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from WebSocket server"""
        if self.websocket:
            await self.websocket.close()
            logger.info("Disconnected from WebSocket server")
    
    async def send_message(self, message: str):
        """Send a text message"""
        if self.websocket:
            await self.websocket.send(message)
            logger.info(f"Sent: {message}")
    
    async def send_command(self, command: str, **kwargs):
        """Send a JSON command"""
        command_data = {"command": command, **kwargs}
        await self.send_message(json.dumps(command_data))
    
    async def listen(self):
        """Listen for messages from server"""
        if not self.websocket:
            logger.error("WebSocket not connected")
            return
            
        try:
            async for message in self.websocket:
                try:
                    data = json.loads(message)
                    await self.handle_message(data)
                except json.JSONDecodeError:
                    logger.info(f"Received text: {message}")
        except websockets.exceptions.ConnectionClosed:
            logger.info("Connection closed by server")
        except Exception as e:
            logger.error(f"Error while listening: {e}")
    
    async def handle_message(self, data: Dict[str, Any]):
        """Handle incoming WebSocket messages"""
        data_code = data.get('data', 0)
        is_error = data.get('isError', 0)
        message = data.get('message', '')
        
        status_text = {
            0: "Neutral",
            1: "Organik",
            2: "Anorganik"
        }.get(data_code, "Unknown")
        
        error_text = " [ERROR]" if is_error == 1 else ""
        
        logger.info(f"Received - Data: {data_code} ({status_text}){error_text} - Message: {message}")
        
        # You can add custom logic here based on data codes
        if data_code == 0:
            if is_error == 0:
                logger.info("ℹ️ Neutral/System message")
            else:
                logger.warning(f"❌ System error: {message}")
        elif data_code == 1 and is_error == 0:
            # Organik detection
            logger.info("🟢 Organik waste detected successfully")
        elif data_code == 2 and is_error == 0:
            # Anorganik detection
            logger.info("🔴 Anorganik waste detected successfully")
        elif is_error == 1:
            # Error state
            logger.warning(f"❌ Detection error: {message}")

async def test_websocket():
    """Test WebSocket functionality"""
    client = WebSocketClient()
    
    if await client.connect():
        # Start listening in background
        listen_task = asyncio.create_task(client.listen())
        
        # Wait a bit for initial messages
        await asyncio.sleep(10)
        
        # Test sending different types of messages
        test_messages = [
            "Hello WebSocket!",
            '{"test": "json message"}',
            "Testing echo functionality"
        ]
        
        for msg in test_messages:
            await client.send_message(msg)
            await asyncio.sleep(2)
        
        # Test commands
        await client.send_command("status")
        await asyncio.sleep(2)
        
        await client.send_command("broadcast_organik", message="Detected organic waste in bin #1")
        await asyncio.sleep(2)
        
        await client.send_command("broadcast_anorganik", message="Detected plastic bottle in bin #2")
        await asyncio.sleep(2)
        
        await client.send_command("detect", is_organik=True, confidence=0.85)
        await asyncio.sleep(2)
        
        await client.send_command("detect", is_organik=False, confidence=0.92)
        await asyncio.sleep(2)
        
        await client.send_command("error_test")
        await asyncio.sleep(2)
        
        await client.send_command("unknown_command")
        await asyncio.sleep(2)
        
        # Keep listening for a bit more
        await asyncio.sleep(5)
        
        # Cancel listening task and disconnect
        listen_task.cancel()
        try:
            await listen_task
        except asyncio.CancelledError:
            pass
        
        await client.disconnect()

async def interactive_client():
    """Interactive WebSocket client"""
    client = WebSocketClient()
    
    if await client.connect():
        print("Connected! Available commands:")
        print("- 'status': Get server status")
        print("- 'organik': Broadcast organik waste detection")
        print("- 'anorganik': Broadcast anorganik waste detection") 
        print("- 'detect organik <confidence>': Simulate organik detection with confidence")
        print("- 'detect anorganik <confidence>': Simulate anorganik detection with confidence")
        print("- 'broadcast <message>': Send broadcast message")
        print("- 'error_test': Test error message")
        print("- 'quit': Exit")
        print("- Any other text will be sent as a regular message")
        
        # Start listening in background
        listen_task = asyncio.create_task(client.listen())
        
        try:
            while True:
                user_input = input("\nEnter message: ").strip()
                
                if user_input.lower() == 'quit':
                    break
                elif user_input.lower() == 'status':
                    await client.send_command("status")
                elif user_input.lower() == 'organik':
                    await client.send_command("broadcast_organik")
                elif user_input.lower() == 'anorganik':
                    await client.send_command("broadcast_anorganik")
                elif user_input.lower() == 'error_test':
                    await client.send_command("error_test")
                elif user_input.lower().startswith('detect '):
                    parts = user_input.split()
                    if len(parts) >= 2:
                        waste_type = parts[1].lower()
                        confidence = float(parts[2]) if len(parts) > 2 else None
                        is_organik = waste_type == 'organik'
                        await client.send_command("detect", is_organik=is_organik, confidence=confidence)
                    else:
                        print("Usage: detect <organik|anorganik> [confidence]")
                elif user_input.lower().startswith('broadcast '):
                    message = user_input[10:]  # Remove 'broadcast ' prefix
                    await client.send_command("broadcast", message=message)
                else:
                    await client.send_message(user_input)
                    
        except KeyboardInterrupt:
            print("\nExiting...")
        except Exception as e:
            print(f"Error: {e}")
        finally:
            listen_task.cancel()
            try:
                await listen_task
            except asyncio.CancelledError:
                pass
            await client.disconnect()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        print("Starting interactive WebSocket client...")
        asyncio.run(interactive_client())
    else:
        print("Starting WebSocket test...")
        asyncio.run(test_websocket())
