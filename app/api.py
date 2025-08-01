import traceback
from fastapi import APIRouter, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import json
import numpy as np
import asyncio
from typing import Dict, Any
import logging
from PIL import Image

from ultralytics import YOLO

from app.config import ENV
from app.websocket_manager import websocket_manager, WebSocketResponse

logger = logging.getLogger(__name__)
model = YOLO(ENV.AI_MODEL_WEIGHT_PATH)

API_ROUTER = APIRouter()

@API_ROUTER.post("/classify")
async def classify_image(file: UploadFile):
    if file.content_type and not file.content_type.startswith('image/'):
        return {
            "isError": True,
            "message": "Invalid file type. Only image files are allowed."
        }
    
    try:
        image = np.array(Image.open(file.file))
        if image is None:
            return {
                "isError": True,
                "message": "Failed to read image data."
            }

        results = model(image)
        label = (results[0].probs.top1 + 2) % 3

        # Broadcast the label to web socket
        response = WebSocketResponse(data=label, isError=0, message="Image classified successfully")
        await websocket_manager.broadcast(response)
        return {
            "isError": False,
            "message": "Image classified successfully. ",
            "label": label
        }
        
    except Exception as e:
        logger.error(f"Error in describe_rock: {e}")
        logger.error(traceback.format_exc())
        return {
            "isError": True,
            "message": "Internal Server Error"
        }
        
    

@API_ROUTER.websocket("/websocket")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint that sends structured data
    Data format: {
        data: int (0=neutral, 1=organik, 2=anorganik), 
        isError: int (0=success, 1=error), 
        message: string
        }
    """
    await websocket_manager.connect(websocket)
    
    try:
        # Send welcome message
        welcome_response = WebSocketResponse(
            data=0,  # neutral for general messages
            isError=0,
            message="WebSocket connection established successfully"
        )
        await websocket_manager.send_personal_message(websocket, welcome_response)
        
        # # Example of sending different types of detection messages
        # example_messages = [
        #     WebSocketResponse(data=1, isError=0, message="WARM UP TEST - Detection: Organik waste detected"),
        #     WebSocketResponse(data=2, isError=0, message="WARM UP TEST - Detection: Anorganik waste detected"), 
        #     WebSocketResponse(data=1, isError=0, message="WARM UP TEST - Classification: Organic material confirmed"),
        #     WebSocketResponse(data=2, isError=0, message="WARM UP TEST - Classification: Inorganic material confirmed"),
        #     WebSocketResponse(data=0, isError=1, message="WARM UP TEST - Warning: Detection system uncertain"),
        #     WebSocketResponse(data=0, isError=1, message="WARM UP TEST -Error: Camera feed interrupted"),
        # ]
        
        # # Send example messages with delay
        # for i, response in enumerate(example_messages):
        #     await asyncio.sleep(3)  # Wait 3 seconds between messages
        #     await websocket_manager.send_personal_message(websocket, response)
        #     logger.info(f"Sent example message {i+1}: {response.to_json()}")
        
        # Keep connection alive and listen for messages from client
        while True:
            try:
                # Wait for message from client
                data = await websocket.receive_text()
                logger.info(f"Received message from client: {data}")
                
                # Parse client message and respond accordingly
                try:
                    client_message = json.loads(data)
                    if isinstance(client_message, dict) and "command" in client_message:
                        await handle_client_command(websocket, client_message)
                    else:
                        # Echo back with confirmation
                        echo_response = WebSocketResponse(
                            data=0,  # Default to organik for echo
                            isError=0,
                            message=f"Received your message: {data}"
                        )
                        await websocket_manager.send_personal_message(websocket, echo_response)
                except json.JSONDecodeError:
                    # If not JSON, treat as plain text
                    echo_response = WebSocketResponse(
                        data=0,  # Default to organik for echo
                        isError=0,
                        message=f"Received text message: {data}"
                    )
                    await websocket_manager.send_personal_message(websocket, echo_response)
                
            except WebSocketDisconnect:
                logger.info("WebSocket disconnected by client")
                break
                
    except WebSocketDisconnect:
        logger.info("WebSocket connection closed")
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        try:
            error_response = WebSocketResponse(
                data=0,
                isError=1,
                message=f"Server error: {str(e)}"
            )
            await websocket_manager.send_personal_message(websocket, error_response)
        except:
            pass
    finally:
        websocket_manager.disconnect(websocket)

async def handle_client_command(websocket: WebSocket, command: Dict[str, Any]):
    """Handle specific commands from client"""
    cmd = command.get("command", "").lower()
    
    if cmd == "status":
        response = WebSocketResponse(
            data=0,  # neutral for status messages
            isError=0,
            message=f"Server status: Online. Active connections: {websocket_manager.get_connection_count()}"
        )
        await websocket_manager.send_personal_message(websocket, response)
    
    elif cmd == "broadcast_organik":
        message = command.get("message", "Organik waste detected")
        await websocket_manager.broadcast_organik(message)
        
        # Confirm to sender
        confirm_response = WebSocketResponse(
            data=1,  # organik
            isError=0,
            message="Organik detection broadcast sent to all clients"
        )
        await websocket_manager.send_personal_message(websocket, confirm_response)
    
    elif cmd == "broadcast_anorganik":
        message = command.get("message", "Anorganik waste detected")
        await websocket_manager.broadcast_anorganik(message)
        
        # Confirm to sender
        confirm_response = WebSocketResponse(
            data=2,  # anorganik
            isError=0,
            message="Anorganik detection broadcast sent to all clients"
        )
        await websocket_manager.send_personal_message(websocket, confirm_response)
    
    elif cmd == "detect":
        # Simulate detection result
        is_organik = command.get("is_organik", True)
        confidence = command.get("confidence")
        await websocket_manager.broadcast_detection_result(is_organik, confidence)
        
        # Confirm to sender
        waste_type = "organik" if is_organik else "anorganik"
        confirm_response = WebSocketResponse(
            data=1 if is_organik else 2,  # 1=organik, 2=anorganik
            isError=0,
            message=f"Detection result ({waste_type}) broadcast sent to all clients"
        )
        await websocket_manager.send_personal_message(websocket, confirm_response)
    
    elif cmd == "broadcast":
        # Legacy broadcast command
        message = command.get("message", "Broadcast message")
        data_val = command.get("data", 0)  # Allow custom data value
        if data_val not in [0, 1, 2]:
            data_val = 0  # Default to neutral
            
        response = WebSocketResponse(
            data=data_val,
            isError=0,
            message=f"Broadcast: {message}"
        )
        await websocket_manager.broadcast(response)
        
        # Confirm to sender
        confirm_response = WebSocketResponse(
            data=0,  # neutral for confirmation
            isError=0,
            message="Broadcast message sent to all connected clients"
        )
        await websocket_manager.send_personal_message(websocket, confirm_response)
    
    elif cmd == "error_test":
        response = WebSocketResponse(
            data=0,  # neutral for error messages
            isError=1,
            message="This is a test error message"
        )
        await websocket_manager.send_personal_message(websocket, response)
    
    else:
        response = WebSocketResponse(
            data=0,  # neutral for error responses
            isError=1,
            message=f"Unknown command: {cmd}. Available commands: status, broadcast_organik, broadcast_anorganik, detect, broadcast, error_test"
        )
        await websocket_manager.send_personal_message(websocket, response)

@API_ROUTER.get("/websocket/status")
async def websocket_status():
    """Get WebSocket connection status"""
    return {
        "active_connections": websocket_manager.get_connection_count(),
        "status": "active"
    }