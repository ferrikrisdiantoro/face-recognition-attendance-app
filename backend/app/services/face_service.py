import cv2
import time
import threading
import logging
import psutil
import gc
import torch
import os
import atexit
import numpy as np
from typing import Optional, Tuple, Any
from insightface.app import FaceAnalysis
from ultralytics import YOLO

# Setup logging
logger = logging.getLogger(__name__)

class FaceService:
    _instance: Optional['FaceService'] = None
    _lock: threading.Lock = threading.Lock()
    
    def __new__(cls) -> 'FaceService':
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(FaceService, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
            
        self.yolo_model: Optional[YOLO] = None
        self.face_app: Optional[FaceAnalysis] = None
        self.camera_lock: threading.Lock = threading.Lock()
        self.current_video: Optional[cv2.VideoCapture] = None
        self.camera_initialized: bool = False
        self.model_lock: threading.Lock = threading.Lock()
        self.request_counter: int = 0
        self.cleanup_interval: int = 100
        self.max_memory_usage: int = 85
        
        # Register cleanup
        atexit.register(self.cleanup_resources)
        self._initialized = True

    def init_models(self) -> bool:
        """Initialize YOLO and InsightFace models"""
        with self.model_lock:
            if self.yolo_model is not None and self.face_app is not None:
                return True
            
            try:
                device = 'cuda' if torch.cuda.is_available() else 'cpu'
                logger.info(f"Initializing models on {device}")
                
                # YOLO
                model_path = os.path.join('app', 'ml_models', 'yolov11n-face.pt')
                if not os.path.exists(model_path):
                    # Try fallback path if moved
                    model_path = os.path.join('ml_models', 'yolov11n-face.pt')
                
                if os.path.exists(model_path):
                    self.yolo_model = YOLO(model_path)
                    if device == 'cuda':
                        self.yolo_model.to('cuda')
                else:
                    logger.error(f"YOLO model not found at {model_path}")
                    return False

                # InsightFace
                self.face_app = FaceAnalysis(name='buffalo_s')
                ctx_id = 0 if device == 'cuda' else -1
                self.face_app.prepare(ctx_id=ctx_id, det_size=(320, 320))
                
                logger.info("Models initialized successfully")
                return True
                
            except Exception as e:
                logger.error(f"Error initializing models: {e}")
                self.yolo_model = None
                self.face_app = None
                return False

    def get_camera(self, timeout: int = 5) -> Optional[cv2.VideoCapture]:
        """Get camera instance with timeout"""
        with self.camera_lock:
            if self.current_video is not None and self.current_video.isOpened():
                return self.current_video

            start_time = time.time()
            camera_configs = [(0, cv2.CAP_DSHOW), (0, cv2.CAP_ANY), (1, cv2.CAP_DSHOW)]
            
            # Cleanup old
            if self.current_video:
                self.current_video.release()
            cv2.destroyAllWindows()
            
            for index, backend in camera_configs:
                if time.time() - start_time > timeout:
                    break
                    
                video = cv2.VideoCapture(index, backend)
                if video.isOpened():
                    video.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    video.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    video.set(cv2.CAP_PROP_FPS, 30)
                    
                    ret, _ = video.read()
                    if ret:
                        self.current_video = video
                        self.camera_initialized = True
                        return video
                    video.release()
            
            return None

    def capture_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """Capture a single frame"""
        video = self.get_camera()
        if not video:
            return False, None
            
        for _ in range(3):
            ret, frame = video.read()
            if ret and frame is not None:
                return True, frame
            time.sleep(0.01)
            
        return False, None

    def check_memory(self) -> None:
        """Check memory and cleanup if needed"""
        self.request_counter += 1
        if self.request_counter % 20 != 0:
            return

        ram_usage = psutil.virtual_memory().percent
        if ram_usage > self.max_memory_usage or self.request_counter > self.cleanup_interval:
            self.force_cleanup()
            self.request_counter = 0

    def force_cleanup(self) -> None:
        """Force memory cleanup"""
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    def cleanup_resources(self) -> None:
        """Release all resources"""
        if self.current_video:
            self.current_video.release()
        cv2.destroyAllWindows()
        self.force_cleanup()

# Singleton instance
face_service = FaceService()
