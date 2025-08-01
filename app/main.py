import os
import logging
from datetime import datetime
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from app.api import API_ROUTER
from app.config import ENV

os.makedirs("storages", exist_ok=True)
os.makedirs("storages/logs", exist_ok=True)

month, year = datetime.now().month, datetime.now().year

logging.basicConfig(
    filename="storages/logs/fastapi_{}_{}.log".format(month, year),
    level=logging.ERROR,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

# Create directories if they do not exist



app = FastAPI(
    title=ENV.APP_NAME,
    openapi_url="/o/documentation/openapi.json",
    version="0.1.0",
)

app.include_router(API_ROUTER, prefix="/v1", tags=["v1"])

@app.get("/camera-interface", response_class=HTMLResponse)
async def get_camera_interface():
    """
    Serve the camera interface HTML page for testing /v1/classify endpoint
    """
    html_content = """
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sampah AI - Camera Interface</title>
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 800px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(15px);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        h1 {
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
            background: linear-gradient(45deg, #FFD700, #FFA500);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .camera-section {
            text-align: center;
            margin-bottom: 30px;
        }

        #video {
            width: 100%;
            max-width: 500px;
            height: 400px;
            border-radius: 15px;
            border: 3px solid rgba(255, 255, 255, 0.3);
            background: #000;
            object-fit: cover;
        }

        #canvas {
            display: none;
        }

        .controls {
            display: flex;
            justify-content: center;
            gap: 15px;
            margin: 20px 0;
            flex-wrap: wrap;
        }

        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 1px;
            position: relative;
            overflow: hidden;
        }

        .btn::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
            transition: left 0.5s;
        }

        .btn:hover::before {
            left: 100%;
        }

        .btn-primary {
            background: linear-gradient(45deg, #4CAF50, #45a049);
            color: white;
            box-shadow: 0 4px 15px rgba(76, 175, 80, 0.4);
        }

        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(76, 175, 80, 0.6);
        }

        .btn-secondary {
            background: linear-gradient(45deg, #2196F3, #1976D2);
            color: white;
            box-shadow: 0 4px 15px rgba(33, 150, 243, 0.4);
        }

        .btn-secondary:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(33, 150, 243, 0.6);
        }

        .btn-danger {
            background: linear-gradient(45deg, #f44336, #d32f2f);
            color: white;
            box-shadow: 0 4px 15px rgba(244, 67, 54, 0.4);
        }

        .btn-danger:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(244, 67, 54, 0.6);
        }

        .btn:disabled {
            background: #666;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }

        .status {
            margin: 20px 0;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
            font-weight: 600;
            border-left: 5px solid;
            backdrop-filter: blur(10px);
        }

        .status.success {
            background: rgba(76, 175, 80, 0.2);
            border-color: #4CAF50;
            color: #4CAF50;
        }

        .status.error {
            background: rgba(244, 67, 54, 0.2);
            border-color: #f44336;
            color: #f44336;
        }

        .status.info {
            background: rgba(33, 150, 243, 0.2);
            border-color: #2196F3;
            color: #2196F3;
        }

        .status.warning {
            background: rgba(255, 193, 7, 0.2);
            border-color: #FFC107;
            color: #FFC107;
        }

        .result-section {
            margin-top: 30px;
            padding: 20px;
            background: rgba(0, 0, 0, 0.2);
            border-radius: 15px;
            display: none;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }

        .result-section.show {
            display: block;
            animation: fadeIn 0.5s ease-in;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .result-card {
            background: rgba(255, 255, 255, 0.1);
            padding: 20px;
            border-radius: 10px;
            margin: 10px 0;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .websocket-status {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 10px 15px;
            border-radius: 25px;
            font-size: 12px;
            font-weight: 600;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.2);
            z-index: 1000;
        }

        .websocket-status.connected {
            background: rgba(76, 175, 80, 0.3);
            color: #4CAF50;
        }

        .websocket-status.disconnected {
            background: rgba(244, 67, 54, 0.3);
            color: #f44336;
        }

        .loading {
            display: none;
            text-align: center;
            padding: 20px;
        }

        .loading.show {
            display: block;
        }

        .spinner {
            width: 40px;
            height: 40px;
            border: 4px solid rgba(255, 255, 255, 0.3);
            border-top: 4px solid #fff;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .waste-type {
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: 600;
            font-size: 14px;
            margin: 5px;
        }

        .waste-type.organik {
            background: rgba(76, 175, 80, 0.3);
            color: #4CAF50;
            border: 1px solid #4CAF50;
        }

        .waste-type.anorganik {
            background: rgba(244, 67, 54, 0.3);
            color: #f44336;
            border: 1px solid #f44336;
        }

        .waste-type.neutral {
            background: rgba(158, 158, 158, 0.3);
            color: #9e9e9e;
            border: 1px solid #9e9e9e;
        }

        @media (max-width: 768px) {
            .container {
                padding: 20px;
                margin: 10px;
            }

            h1 {
                font-size: 2em;
            }

            #video {
                height: 300px;
            }

            .controls {
                flex-direction: column;
            }

            .btn {
                width: 100%;
                margin: 5px 0;
            }
        }
    </style>
</head>
<body>
    <div class="websocket-status" id="wsStatus">🔌 Menghubungkan...</div>
    
    <div class="container">
        <h1>🤖 Sampah AI - Interface Kamera</h1>
        
        <div class="camera-section">
            <video id="video" autoplay playsinline muted></video>
            <canvas id="canvas"></canvas>
        </div>
        
        <div class="controls">
            <button id="startCamera" class="btn btn-secondary">📷 Mulai Kamera</button>
            <button id="captureBtn" class="btn btn-primary" disabled>🔍 Klasifikasi Gambar</button>
            <button id="stopCamera" class="btn btn-danger" disabled>⏹️ Hentikan Kamera</button>
        </div>
        
        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p>Menganalisis gambar...</p>
        </div>
        
        <div id="status" class="status info">
            Siap untuk memulai klasifikasi sampah
        </div>
        
        <div id="resultSection" class="result-section">
            <h3>🎯 Hasil Klasifikasi</h3>
            <div id="classificationResult" class="result-card"></div>
        </div>
    </div>

    <script>
        let video, canvas, ctx;
        let stream = null;
        let websocket = null;
        
        // API endpoints - adjust the base URL if needed
        const API_BASE = '/v1';
        const WS_URL = `ws://${window.location.host}/v1/websocket`;

        // Initialize WebSocket connection
        function initWebSocket() {
            try {
                websocket = new WebSocket(WS_URL);
                
                websocket.onopen = function() {
                    updateWSStatus('connected');
                    console.log('WebSocket terhubung');
                };
                
                websocket.onmessage = function(event) {
                    const data = JSON.parse(event.data);
                    console.log('Pesan WebSocket:', data);
                    
                    // Tampilkan notifikasi WebSocket
                    showWebSocketNotification(data);
                };
                
                websocket.onclose = function() {
                    updateWSStatus('disconnected');
                    console.log('WebSocket terputus');
                    // Coba reconnect setelah 3 detik
                    setTimeout(initWebSocket, 3000);
                };
                
                websocket.onerror = function(error) {
                    updateWSStatus('disconnected');
                    console.error('WebSocket error:', error);
                };
                
            } catch (error) {
                updateWSStatus('disconnected');
                console.error('Gagal menghubungkan WebSocket:', error);
            }
        }

        function updateWSStatus(status) {
            const wsStatus = document.getElementById('wsStatus');
            if (status === 'connected') {
                wsStatus.textContent = '🟢 WebSocket Terhubung';
                wsStatus.className = 'websocket-status connected';
            } else {
                wsStatus.textContent = '🔴 WebSocket Terputus';
                wsStatus.className = 'websocket-status disconnected';
            }
        }

        function showWebSocketNotification(data) {
            let message = data.message;
            let type = 'info';
            
            if (data.isError) {
                type = 'error';
            } else if (data.data === 1) { // Organik
                type = 'success';
                message = `🟢 ${message}`;
            } else if (data.data === 2) { // Anorganik
                type = 'warning';
                message = `🔴 ${message}`;
            } else { // Neutral
                message = `ℹ️ ${message}`;
            }
            
            showNotification(message, type);
        }

        function showNotification(message, type = 'info') {
            const status = document.getElementById('status');
            status.textContent = message;
            status.className = `status ${type}`;
        }

        function showLoading(show = true) {
            const loading = document.getElementById('loading');
            const captureBtn = document.getElementById('captureBtn');
            
            if (show) {
                loading.classList.add('show');
                captureBtn.disabled = true;
            } else {
                loading.classList.remove('show');
                captureBtn.disabled = false;
            }
        }

        // Initialize camera elements
        function initCamera() {
            video = document.getElementById('video');
            canvas = document.getElementById('canvas');
            ctx = canvas.getContext('2d');
        }

        // Start camera
        async function startCamera() {
            try {
                stream = await navigator.mediaDevices.getUserMedia({ 
                    video: { 
                        width: { ideal: 640 }, 
                        height: { ideal: 480 },
                        facingMode: 'environment' // Use rear camera if available
                    } 
                });
                video.srcObject = stream;
                
                document.getElementById('startCamera').disabled = true;
                document.getElementById('captureBtn').disabled = false;
                document.getElementById('stopCamera').disabled = false;
                
                showNotification('📷 Kamera berhasil dinyalakan', 'success');
            } catch (err) {
                console.error('Error mengakses kamera:', err);
                showNotification('❌ Tidak dapat mengakses kamera. Periksa izin kamera.', 'error');
            }
        }

        // Stop camera
        function stopCamera() {
            if (stream) {
                stream.getTracks().forEach(track => track.stop());
                stream = null;
            }
            
            document.getElementById('startCamera').disabled = false;
            document.getElementById('captureBtn').disabled = true;
            document.getElementById('stopCamera').disabled = true;
            
            showNotification('⏹️ Kamera dihentikan', 'info');
        }

        // Capture and classify image
        async function captureAndClassify() {
            if (!stream) return;

            showLoading(true);
            showNotification('🔍 Mengambil foto dan menganalisis...', 'info');

            // Set canvas dimensions to match video
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            
            // Draw current video frame to canvas
            ctx.drawImage(video, 0, 0);
            
            // Convert canvas to blob
            canvas.toBlob(async (blob) => {
                if (!blob) {
                    showLoading(false);
                    showNotification('❌ Gagal mengambil foto', 'error');
                    return;
                }

                try {
                    // Create form data
                    const formData = new FormData();
                    formData.append('file', blob, 'capture.jpg');

                    // Send to classification API
                    const response = await fetch(`${API_BASE}/classify`, {
                        method: 'POST',
                        body: formData
                    });

                    const result = await response.json();
                    
                    showLoading(false);
                    
                    if (result.isError) {
                        showNotification(`❌ ${result.message}`, 'error');
                    } else {
                        displayClassificationResult(result);
                    }

                } catch (error) {
                    console.error('Classification error:', error);
                    showLoading(false);
                    showNotification('❌ Terjadi kesalahan jaringan. Coba lagi.', 'error');
                }
            }, 'image/jpeg', 0.8);
        }

        // Display classification results
        function displayClassificationResult(result) {
            const resultSection = document.getElementById('resultSection');
            const classificationResult = document.getElementById('classificationResult');
            
            let wasteTypeText = '';
            let wasteTypeClass = '';
            let emoji = '';
            
            switch(result.label) {
                case 0:
                    wasteTypeText = 'Neutral';
                    wasteTypeClass = 'neutral';
                    emoji = '⚪';
                    break;
                case 1:
                    wasteTypeText = 'Organik';
                    wasteTypeClass = 'organik';
                    emoji = '🟢';
                    break;
                case 2:
                    wasteTypeText = 'Anorganik';
                    wasteTypeClass = 'anorganik';
                    emoji = '🔴';
                    break;
                default:
                    wasteTypeText = 'Tidak Dikenal';
                    wasteTypeClass = 'neutral';
                    emoji = '❓';
            }
            
            classificationResult.innerHTML = `
                <div style="text-align: center;">
                    <h4>${emoji} Hasil Klasifikasi</h4>
                    <div class="waste-type ${wasteTypeClass}">
                        ${wasteTypeText}
                    </div>
                    <p style="margin-top: 15px;">
                        <strong>Kode Label:</strong> ${result.label}
                    </p>
                    <p style="margin-top: 10px; font-size: 14px; opacity: 0.8;">
                        ${result.message}
                    </p>
                </div>
            `;
            
            resultSection.classList.add('show');
            showNotification(`✅ Klasifikasi selesai: ${wasteTypeText}`, 'success');
        }

        // Initialize everything when page loads
        document.addEventListener('DOMContentLoaded', function() {
            initCamera();
            initWebSocket();
            
            // Event listeners
            document.getElementById('startCamera').addEventListener('click', startCamera);
            document.getElementById('stopCamera').addEventListener('click', stopCamera);
            document.getElementById('captureBtn').addEventListener('click', captureAndClassify);
            
            // Handle page unload
            window.addEventListener('beforeunload', function() {
                stopCamera();
                if (websocket) {
                    websocket.close();
                }
            });
            
            // Show initial instructions
            setTimeout(() => {
                showNotification('👆 Klik "Mulai Kamera" untuk memulai klasifikasi sampah', 'info');
            }, 1000);
        });
    </script>
</body>
</html>
"""
    return HTMLResponse(content=html_content)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app=app, host=ENV.APP_HOST, port=ENV.APP_PORT, reload=True)

