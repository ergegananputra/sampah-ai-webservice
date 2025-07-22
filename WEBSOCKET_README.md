# WebSocket API Documentation

## Overview

WebSocket endpoint yang mengirimkan data terstruktur dengan format berikut:

```json
{
    "data": 0,        // Integer: 0 (neutral), 1 (organik), atau 2 (anorganik)
    "isError": 0,     // Integer: 0 (normal) atau 1 (error)  
    "message": ""     // String: Pesan deskriptif
}
```

## Data Codes

| Code | Description |
|------|-------------|
| 0    | Neutral     |
| 1    | Organik     |
| 2    | Anorganik   |

## Error Codes

| Code | Description |
|------|-------------|
| 0    | Normal/Success |
| 1    | Error/Warning  |

## Endpoint

**WebSocket URL:** `ws://localhost:8080/v1/websocket`

## Cara Menggunakan

### 1. Menjalankan Server

```bash
cd /home/ergeg/projects/kkn/sampah-ai
python app/main.py
```

Server akan berjalan di `http://localhost:8080`

### 2. Testing dengan HTML Client

Buka file `websocket_test.html` di browser untuk test WebSocket secara interaktif.

### 3. Testing dengan Python Client

```bash
# Test otomatis
python test_websocket_client.py

# Test interaktif
python test_websocket_client.py interactive
```

## Fitur WebSocket

### Automatic Messages
Server akan mengirimkan pesan contoh secara otomatis setelah koneksi terbentuk:

1. **Welcome Message**: `{"data": 0, "isError": 0, "message": "WebSocket connection established successfully"}`
2. **Organik Detection**: `{"data": 1, "isError": 0, "message": "Detection: Organik waste detected"}`  
3. **Anorganik Detection**: `{"data": 2, "isError": 0, "message": "Detection: Anorganik waste detected"}`
4. **Classification Confirmed**: `{"data": 1, "isError": 0, "message": "Classification: Organic material confirmed"}`
5. **System Warning**: `{"data": 0, "isError": 1, "message": "Warning: Detection system uncertain"}`
6. **System Error**: `{"data": 0, "isError": 1, "message": "Error: Camera feed interrupted"}`

### Commands dari Client

Kirim JSON command untuk fitur khusus:

#### 1. Status Command
```json
{"command": "status"}
```
**Response:**
```json
{"data": 0, "isError": 0, "message": "Server status: Online. Active connections: 1"}
```

#### 2. Broadcast Organik Command
```json
{"command": "broadcast_organik", "message": "Detected organic waste in bin #1"}
```
**Response:** Broadcasts organik detection (data=1) to all connected clients.

#### 3. Broadcast Anorganik Command  
```json
{"command": "broadcast_anorganik", "message": "Detected plastic bottle in bin #2"}
```
**Response:** Broadcasts anorganik detection (data=2) to all connected clients.

#### 4. Detection Command
```json
{"command": "detect", "is_organik": true, "confidence": 0.85}
```
**Response:** Broadcasts detection result with confidence level (data=1 for organik, data=2 for anorganik).

#### 5. Legacy Broadcast Command  
```json
{"command": "broadcast", "message": "Hello everyone!", "data": 0}
```
Mengirim pesan ke semua client (data dapat berupa 0, 1, atau 2).

#### 6. Error Test Command
```json
{"command": "error_test"}  
```
**Response:**
```json
{"data": 0, "isError": 1, "message": "This is a test error message"}
```

### Echo Messages
Semua pesan teks yang dikirim akan di-echo kembali dengan format:
```json
{"data": 0, "isError": 0, "message": "Received your message: [your_message]"}
```

## Connection Management

### Multiple Connections
Server mendukung multiple WebSocket connections secara bersamaan.

### Connection Status API
**GET** `http://localhost:8080/v1/websocket/status`

**Response:**
```json
{
    "active_connections": 2,
    "status": "active"
}
```

## Error Handling

Server akan menangani berbagai error dan mengirimkan response error yang sesuai:

- Connection errors
- JSON parsing errors  
- Invalid commands
- Server exceptions

## Contoh Penggunaan dalam JavaScript

```javascript
const socket = new WebSocket('ws://localhost:8080/v1/websocket');

socket.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('Data:', data.data);
    console.log('IsError:', data.isError); 
    console.log('Message:', data.message);
    
    // Handle berbagai status
    switch(data.data) {
        case 0:
            console.log('Neutral/System message');
            break;
        case 1:
            console.log('Organik waste detected');
            break;
        case 2:
            console.log('Anorganik waste detected');
            break;
    }
    
    // Handle errors
    if (data.isError === 1) {
        console.error('Error occurred:', data.message);
    }
};

// Kirim command
socket.send(JSON.stringify({"command": "status"}));

// Kirim broadcast organik
socket.send(JSON.stringify({
    "command": "broadcast_organik", 
    "message": "Organic waste detected in bin #1"
}));

// Kirim broadcast anorganik
socket.send(JSON.stringify({
    "command": "broadcast_anorganik", 
    "message": "Plastic bottle detected in bin #2"
}));

// Kirim detection result
socket.send(JSON.stringify({
    "command": "detect", 
    "is_organik": true,
    "confidence": 0.85
}));
```

## Contoh Penggunaan dalam Python

```python
import asyncio
import websockets
import json

async def client():
    uri = "ws://localhost:8080/v1/websocket"
    async with websockets.connect(uri) as websocket:
        # Listen for messages
        async for message in websocket:
            data = json.loads(message)
            print(f"Data: {data['data']}, Error: {data['isError']}, Message: {data['message']}")
            
        # Send command
        await websocket.send(json.dumps({"command": "status"}))
        
        # Send organik detection
        await websocket.send(json.dumps({
            "command": "broadcast_organik",
            "message": "Banana peel detected"
        }))
        
        # Send anorganik detection  
        await websocket.send(json.dumps({
            "command": "broadcast_anorganik",
            "message": "Plastic bottle detected"
        }))
        
        # Send detection with confidence
        await websocket.send(json.dumps({
            "command": "detect",
            "is_organik": True,
            "confidence": 0.92
        }))

asyncio.run(client())
```

## Logging

Server mencatat semua aktivitas WebSocket di log file:
- Connection/disconnection events
- Messages sent/received
- Errors dan exceptions

## Security Notes

- Saat ini WebSocket tidak memiliki authentication
- Untuk production, pertimbangkan menambah:
  - Authentication/Authorization
  - Rate limiting
  - Input validation yang lebih ketat
  - CORS configuration
  - WSS (WebSocket Secure) untuk HTTPS
