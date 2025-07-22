"""
Utility functions for Sampah AI Classifier
"""

import cv2
import numpy as np
import base64
from PIL import Image
from io import BytesIO
import logging
from typing import Tuple, Optional
from config import MAX_IMAGE_SIZE, SUPPORTED_IMAGE_FORMATS

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def validate_image_format(filename: str) -> bool:
    """Validate if image format is supported"""
    ext = filename.lower().split('.')[-1]
    return ext in SUPPORTED_IMAGE_FORMATS

def validate_image_size(image_data: bytes) -> bool:
    """Validate image size"""
    return len(image_data) <= MAX_IMAGE_SIZE

def preprocess_image(image: np.ndarray, target_size: Tuple[int, int] = (640, 640)) -> np.ndarray:
    """
    Preprocess image for YOLO model
    Args:
        image: Input image as numpy array
        target_size: Target size for resizing
    Returns:
        Preprocessed image
    """
    try:
        # Resize image while maintaining aspect ratio
        h, w = image.shape[:2]
        scale = min(target_size[0]/w, target_size[1]/h)
        new_w, new_h = int(w * scale), int(h * scale)
        
        # Resize image
        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        
        # Create new image with target size and pad if necessary
        new_image = np.ones((target_size[1], target_size[0], 3), dtype=np.uint8) * 114
        
        # Calculate padding
        top = (target_size[1] - new_h) // 2
        left = (target_size[0] - new_w) // 2
        
        # Place resized image in center
        new_image[top:top+new_h, left:left+new_w] = resized
        
        return new_image
        
    except Exception as e:
        logger.error(f"Error in image preprocessing: {e}")
        return image

def encode_image_to_base64(image: np.ndarray, format: str = 'JPEG') -> str:
    """
    Encode numpy image array to base64 string
    Args:
        image: Image as numpy array
        format: Image format (JPEG, PNG)
    Returns:
        Base64 encoded string
    """
    try:
        # Convert BGR to RGB if needed
        if len(image.shape) == 3 and image.shape[2] == 3:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            image_rgb = image
        
        # Convert to PIL Image
        pil_image = Image.fromarray(image_rgb)
        
        # Save to bytes
        buffer = BytesIO()
        pil_image.save(buffer, format=format, quality=85)
        
        # Encode to base64
        base64_string = base64.b64encode(buffer.getvalue()).decode()
        
        return f"data:image/{format.lower()};base64,{base64_string}"
        
    except Exception as e:
        logger.error(f"Error encoding image to base64: {e}")
        return ""

def decode_base64_to_image(base64_string: str) -> Optional[np.ndarray]:
    """
    Decode base64 string to numpy image array
    Args:
        base64_string: Base64 encoded image string
    Returns:
        Image as numpy array or None if failed
    """
    try:
        # Remove data URL prefix if present
        if "data:image" in base64_string:
            base64_string = base64_string.split(",")[1]
        
        # Decode base64
        image_data = base64.b64decode(base64_string)
        
        # Validate size
        if not validate_image_size(image_data):
            logger.warning(f"Image size too large: {len(image_data)} bytes")
            return None
        
        # Convert to numpy array
        nparr = np.frombuffer(image_data, np.uint8)
        
        # Decode image
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            logger.error("Failed to decode image")
            return None
            
        return image
        
    except Exception as e:
        logger.error(f"Error decoding base64 image: {e}")
        return None

def draw_predictions(image: np.ndarray, predictions: list) -> np.ndarray:
    """
    Draw bounding boxes and labels on image
    Args:
        image: Input image
        predictions: List of prediction dictionaries
    Returns:
        Image with drawn predictions
    """
    try:
        result_image = image.copy()
        
        for pred in predictions:
            bbox = pred.get('bbox', {})
            class_name = pred.get('class_name', 'Unknown')
            waste_type = pred.get('waste_type', 'Unknown')
            confidence = pred.get('confidence', 0.0)
            
            x1, y1, x2, y2 = int(bbox['x1']), int(bbox['y1']), int(bbox['x2']), int(bbox['y2'])
            
            # Choose color based on waste type
            if waste_type == 'organik':
                color = (0, 255, 0)  # Green for organic
                data_code = 1  # Data code for organik
            elif waste_type == 'anorganik':
                color = (0, 0, 255)  # Red for inorganic  
                data_code = 2  # Data code for anorganik
            else:
                color = (128, 128, 128)  # Gray for unknown
                data_code = 0  # Neutral for unknown
            
            # Draw bounding box
            cv2.rectangle(result_image, (x1, y1), (x2, y2), color, 2)
            
            # Prepare label text
            label = f"{class_name} ({waste_type}) {confidence:.2f}"
            
            # Get text size
            (text_width, text_height), baseline = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
            )
            
            # Draw label background
            cv2.rectangle(
                result_image, 
                (x1, y1 - text_height - baseline - 5), 
                (x1 + text_width, y1), 
                color, 
                -1
            )
            
            # Draw label text
            cv2.putText(
                result_image, 
                label, 
                (x1, y1 - baseline - 2), 
                cv2.FONT_HERSHEY_SIMPLEX, 
                0.5, 
                (255, 255, 255), 
                1
            )
        
        return result_image
        
    except Exception as e:
        logger.error(f"Error drawing predictions: {e}")
        return image

def calculate_waste_statistics(predictions: list) -> dict:
    """
    Calculate statistics from predictions
    Args:
        predictions: List of prediction dictionaries
    Returns:
        Statistics dictionary
    """
    try:
        total_objects = len(predictions)
        organic_count = 0
        non_organic_count = 0
        confidence_sum = 0.0
        
        for pred in predictions:
            waste_type = pred.get('waste_type', '')
            confidence = pred.get('confidence', 0.0)
            
            if waste_type == 'organik':
                organic_count += 1
            else:
                non_organic_count += 1
            
            confidence_sum += confidence
        
        avg_confidence = confidence_sum / total_objects if total_objects > 0 else 0.0
        organic_percentage = (organic_count / total_objects * 100) if total_objects > 0 else 0.0
        non_organic_percentage = (non_organic_count / total_objects * 100) if total_objects > 0 else 0.0
        
        return {
            'total_objects': total_objects,
            'organic_count': organic_count,
            'non_organic_count': non_organic_count,
            'organic_percentage': round(organic_percentage, 1),
            'non_organic_percentage': round(non_organic_percentage, 1),
            'average_confidence': round(avg_confidence, 3)
        }
        
    except Exception as e:
        logger.error(f"Error calculating statistics: {e}")
        return {
            'total_objects': 0,
            'organic_count': 0,
            'non_organic_count': 0,
            'organic_percentage': 0.0,
            'non_organic_percentage': 0.0,
            'average_confidence': 0.0
        }

def get_websocket_data_code(waste_type: str) -> int:
    """
    Get WebSocket data code based on waste type
    Args:
        waste_type: Type of waste ('organik', 'anorganik', or other)
    Returns:
        Data code (0=neutral, 1=organik, 2=anorganik)
    """
    if waste_type.lower() == 'organik':
        return 1
    elif waste_type.lower() == 'anorganik':
        return 2
    else:
        return 0  # Neutral/unknown

def format_websocket_detection_message(class_name: str, waste_type: str, confidence: float) -> dict:
    """
    Format detection result for WebSocket broadcasting
    Args:
        class_name: Detected class name
        waste_type: Type of waste
        confidence: Confidence score
    Returns:
        Dictionary ready for WebSocket broadcast
    """
    return {
        'data': get_websocket_data_code(waste_type),
        'isError': 1 if confidence < 0.5 else 0,  # Mark low confidence as error
        'message': f"Detected: {class_name} ({waste_type}) - {confidence:.1%} confidence",
        'metadata': {
            'class_name': class_name,
            'waste_type': waste_type,
            'confidence': confidence
        }
    }
