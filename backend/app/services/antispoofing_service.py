import cv2
import numpy as np
import logging

# Setup logging
logger = logging.getLogger(__name__)

# STATIC FUNCTIONS (Pure Logic)

def calculate_texture_lbp(image):
    """Enhanced Local Binary Pattern for texture analysis - STRICT PHOTO DETECTION"""
    try:
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Ensure minimum face size for reliable analysis
        if gray.shape[0] < 80 or gray.shape[1] < 80:
            return 0.15  # Very low score for small faces
        
        # Enhanced LBP parameters for better discrimination
        radius = 3  # Increased radius for more detailed patterns
        n_points = 8 * radius
        
        # Calculate LBP with enhanced parameters
        lbp = np.zeros_like(gray, dtype=np.uint8)
        
        for i in range(radius, gray.shape[0] - radius):
            for j in range(radius, gray.shape[1] - radius):
                center = int(gray[i, j])
                binary = 0
                
                for k in range(n_points):
                    angle = 2 * np.pi * k / n_points
                    x = int(i + radius * np.cos(angle))
                    y = int(j + radius * np.sin(angle))
                    
                    if 0 <= x < gray.shape[0] and 0 <= y < gray.shape[1]:
                        if int(gray[x, y]) >= center:
                            binary |= (1 << k)
                
                lbp[i, j] = binary
        
        # Calculate histogram with finer granularity
        hist = cv2.calcHist([lbp], [0], None, [256], [0, 256])
        hist = hist.flatten()
        hist = hist / (np.sum(hist) + 1e-10)
        
        # Calculate multiple texture metrics
        entropy = -np.sum(hist * np.log2(hist + 1e-10))
        uniformity = np.sum(hist**2)  # Energy/uniformity measure
        
        # NEW: Calculate pattern uniformity (real faces have more uniform patterns)
        uniform_patterns = 0
        for i in range(256):
            binary_str = format(i, '08b')
            transitions = sum(1 for j in range(8) if binary_str[j] != binary_str[(j+1)%8])
            if transitions <= 2:  # Uniform patterns have <= 2 transitions
                uniform_patterns += hist[i]
        
        # STRICT LOGIC: Photos have irregular patterns and high entropy
        normalized_entropy = min(max(entropy / 8.0, 0.0), 1.0)
        
        # Real faces should have:
        # - Lower entropy (more predictable patterns)
        # - Higher uniformity
        # - More uniform LBP patterns
        
        # VERY STRICT: Photos typically have entropy > 0.6, real faces < 0.5
        if normalized_entropy > 0.6:  # Clear photo indicator
            return max(0.05, 0.3 - normalized_entropy)  # Very low score
        elif normalized_entropy > 0.5:  # Suspicious range
            return max(0.1, 0.4 - normalized_entropy)
        elif uniformity < 0.01:  # Too much variation = likely photo
            return max(0.1, uniformity * 20)
        elif uniform_patterns < 0.3:  # Not enough uniform patterns
            return max(0.15, uniform_patterns * 1.5)
        else:
            # Good indicators for real face
            base_score = min(0.8, 0.4 + (0.6 - normalized_entropy) + uniformity * 5 + uniform_patterns)
            return min(base_score, 0.85)  # Cap at 0.85 to require other checks too
            
    except Exception as e:
        logger.error(f"Error in enhanced texture analysis: {e}")
        return 0.1  # Very low score on error

def detect_motion_patterns(current_frame, frame_history):
    """Enhanced motion detection with stricter static image detection"""
    try:
        if len(frame_history) < 5:  # Need more frames for reliable motion analysis
            return 0.1  # Very low score for insufficient frames
        
        # Convert to grayscale
        if len(current_frame.shape) == 3:
            current_gray = cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY)
        else:
            current_gray = current_frame
        
        motion_scores = []
        variance_scores = []
        recent_frames = list(frame_history)[-5:]  # Use more frames
        
        # Calculate motion between consecutive frames
        for i, prev_frame in enumerate(recent_frames):
            try:
                if len(prev_frame.shape) == 3:
                    prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
                else:
                    prev_gray = prev_frame
                
                if prev_gray.shape != current_gray.shape:
                    prev_gray = cv2.resize(prev_gray, (current_gray.shape[1], current_gray.shape[0]))
                
                # Multiple motion detection methods
                diff = cv2.absdiff(current_gray, prev_gray)
                
                # Apply Gaussian blur to reduce noise
                diff_blur = cv2.GaussianBlur(diff, (5, 5), 0)
                
                # Calculate different motion metrics
                mean_diff = np.mean(diff_blur)
                std_diff = np.std(diff_blur)
                
                motion_scores.append(float(mean_diff))
                variance_scores.append(float(std_diff))
                
                # Weight recent frames more heavily
                weight = (i + 1) / len(recent_frames)
                motion_scores[-1] *= weight
                variance_scores[-1] *= weight
                
            except Exception as e:
                logger.error(f"Motion detection frame comparison error: {e}")
                continue
        
        if not motion_scores:
            return 0.05
        
        avg_motion = np.mean(motion_scores)
        avg_variance = np.mean(variance_scores)
        
        # MUCH STRICTER MOTION REQUIREMENTS
        # Static photos/screens have virtually ZERO motion
        if avg_motion < 1.0:  # Almost no motion = definitely static
            return max(0.05, avg_motion / 10.0)  # Very low score
        elif avg_motion < 2.0:  # Very little motion = likely static
            return max(0.1, avg_motion / 8.0)
        elif 2.0 <= avg_motion <= 8.0:  # Acceptable natural motion range
            base_score = min(avg_motion / 6.0, 0.7)
            # Bonus for consistent variance (natural micro-movements)
            if avg_variance > 1.0:
                base_score = min(base_score + 0.2, 0.8)
            return base_score
        elif 8.0 < avg_motion <= 20.0:  # Higher motion but still acceptable
            return max(0.4, 0.8 - (avg_motion - 8.0) / 30.0)
        else:  # Too much motion = camera shake or other issues
            return max(0.2, 0.6 - (avg_motion - 20.0) / 40.0)
        
    except Exception as e:
        logger.error(f"Error in enhanced motion detection: {e}")
        return 0.05

def analyze_color_distribution(face_region):
    """Enhanced color analysis with stricter photo detection"""
    try:
        if face_region.shape[0] < 40 or face_region.shape[1] < 40:
            return 0.2
        
        # Convert to multiple color spaces for comprehensive analysis
        hsv = cv2.cvtColor(face_region, cv2.COLOR_BGR2HSV)
        lab = cv2.cvtColor(face_region, cv2.COLOR_BGR2LAB)
        
        # Enhanced skin tone analysis in HSV
        # Multiple skin tone ranges for better coverage
        skin_masks = []
        
        # Light skin
        lower_skin1 = np.array([0, 20, 70])
        upper_skin1 = np.array([20, 255, 255])
        skin_masks.append(cv2.inRange(hsv, lower_skin1, upper_skin1))
        
        # Medium skin
        lower_skin2 = np.array([0, 25, 50])
        upper_skin2 = np.array([25, 255, 200])
        skin_masks.append(cv2.inRange(hsv, lower_skin2, upper_skin2))
        
        # Combine skin masks
        combined_skin_mask = skin_masks[0]
        for mask in skin_masks[1:]:
            combined_skin_mask = cv2.bitwise_or(combined_skin_mask, mask)
        
        skin_ratio = np.sum(combined_skin_mask > 0) / (face_region.shape[0] * face_region.shape[1])
        
        # Skin tone score with stricter requirements
        if 0.25 <= skin_ratio <= 0.65:  # Good skin tone range
            skin_score = min(0.7, skin_ratio + 0.2)
        elif 0.15 <= skin_ratio < 0.25:  # Marginal
            skin_score = 0.3
        else:
            skin_score = 0.15  # Poor skin tone = likely not real face
        
        # Enhanced color variance analysis
        b, g, r = cv2.split(face_region)
        
        # Calculate multiple variance metrics
        std_b = float(np.std(b.astype(np.float32)))
        std_g = float(np.std(g.astype(np.float32)))
        std_r = float(np.std(r.astype(np.float32)))
        
        # Color channel correlation (photos often have unnatural correlations)
        corr_bg = np.corrcoef(b.flatten(), g.flatten())[0, 1]
        corr_br = np.corrcoef(b.flatten(), r.flatten())[0, 1]
        corr_gr = np.corrcoef(g.flatten(), r.flatten())[0, 1]
        
        avg_correlation = abs(corr_bg) + abs(corr_br) + abs(corr_gr)
        
        avg_std = (std_b + std_g + std_r) / 3.0
        
        # STRICTER variance requirements
        if avg_std < 8.0:  # Too little variance = likely flat printed photo
            variance_score = max(0.05, avg_std / 20.0)
        elif avg_std < 12.0:  # Still suspicious
            variance_score = max(0.15, avg_std / 15.0)
        elif 12.0 <= avg_std <= 35.0:  # Good variance range for real faces
            variance_score = min(0.7, avg_std / 30.0)
        else:  # Too much variance = over-processed or noisy
            variance_score = max(0.3, 0.8 - (avg_std - 35.0) / 40.0)
        
        # Penalty for unnatural color correlations (typical in photos)
        if avg_correlation > 2.5:  # Too high correlation = processed image
            correlation_penalty = 0.8
        else:
            correlation_penalty = 1.0
        
        # Lab color space analysis (better for skin detection)
        l_channel = lab[:,:,0]
        a_channel = lab[:,:,1]
        b_channel = lab[:,:,2]
        
        # Natural skin should have specific ranges in Lab space
        l_mean = np.mean(l_channel)
        a_mean = np.mean(a_channel)
        b_mean = np.mean(b_channel)
        
        # Check if Lab values are in natural skin range
        lab_score = 1.0
        if l_mean < 30 or l_mean > 200:  # Lightness out of skin range
            lab_score *= 0.7
        if a_mean < 120 or a_mean > 150:  # a* channel out of skin range  
            lab_score *= 0.8
        if b_mean < 110 or b_mean > 140:  # b* channel out of skin range
            lab_score *= 0.8
        
        # Combine all scores with stricter weighting
        final_score = (
            skin_score * 0.3 + 
            variance_score * 0.4 + 
            lab_score * 0.3
        ) * correlation_penalty
        
        return float(max(min(final_score, 0.75), 0.05))  # Cap max score to require other checks

    except Exception as e:
        logger.error(f"Error in enhanced color analysis: {e}")
        return 0.2

def detect_screen_moire(face_region):
    """Enhanced moire/screen pattern detection with FFT analysis"""
    try:
        if len(face_region.shape) == 3:
            gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        else:
            gray = face_region
        
        if gray.shape[0] < 40 or gray.shape[1] < 40:
            return 0.3
        
        # FFT analysis
        f_transform = np.fft.fft2(gray.astype(np.float32))
        f_shift = np.fft.fftshift(f_transform)
        magnitude_spectrum = np.log(np.abs(f_shift) + 1)
        
        rows, cols = gray.shape
        crow, ccol = rows // 2, cols // 2
        
        # High frequency mask
        high_freq_mask = np.zeros((rows, cols), np.uint8)
        cv2.circle(high_freq_mask, (ccol, crow), min(rows, cols) // 6, 255, -1)
        high_freq_mask = 255 - high_freq_mask
        
        # Calculate energy in high frequencies
        high_freq_energy = np.sum(magnitude_spectrum * (high_freq_mask / 255.0))
        total_energy = np.sum(magnitude_spectrum)
        high_freq_ratio = high_freq_energy / (total_energy + 1e-10)
        
        # Gradient analysis
        grad_x3 = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y3 = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        grad_magnitude3 = np.sqrt(grad_x3**2 + grad_y3**2)
        
        mean_grad3 = float(np.mean(grad_magnitude3))
        std_grad3 = float(np.std(grad_magnitude3))
        
        # Autocorrelation
        normalized = (gray - np.mean(gray)) / (np.std(gray) + 1e-10)
        autocorr = cv2.filter2D(normalized, -1, normalized)
        autocorr_std = np.std(autocorr)
        
        score = 0.7  # Base score
        
        # Penalty for high frequency artifacts
        if high_freq_ratio > 0.15:
            score *= max(0.3, 1.0 - (high_freq_ratio - 0.15) * 3)
        
        # Penalty for artificial gradients
        if mean_grad3 > 30 or std_grad3 > 25:
            score *= max(0.4, 1.0 - (mean_grad3 - 30) / 50.0)
        
        # Penalty for high autocorrelation
        if autocorr_std > 0.8:
            score *= max(0.4, 1.0 - (autocorr_std - 0.8))
        
        return float(max(min(score, 0.8), 0.1))
        
    except Exception as e:
        logger.error(f"Error in enhanced moire detection: {e}")
        return 0.3

def calculate_face_depth_estimation(face_region):
    """Enhanced depth estimation with multiple techniques"""
    try:
        if len(face_region.shape) == 3:
            gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        else:
            gray = face_region
        
        if gray.shape[0] < 40 or gray.shape[1] < 40:
            return 0.3
        
        # Edge-based depth
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)
        edges1 = cv2.Canny(enhanced, 30, 80)
        edge_density1 = np.sum(edges1 > 0) / (edges1.shape[0] * edges1.shape[1])
        
        # Laplacian variance
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        laplacian_var = np.var(laplacian)
        
        score = 0.5  # Base score
        
        if 0.08 <= edge_density1 <= 0.25:
            score += 0.2
        elif edge_density1 < 0.03:
            score *= 0.4
        elif edge_density1 > 0.4:
            score *= 0.5
        
        if 200 <= laplacian_var <= 2000:
            score += 0.15
        elif laplacian_var < 100:
            score *= 0.3
        elif laplacian_var > 3000:
            score *= 0.6
        
        return float(max(min(score, 0.8), 0.1))
            
    except Exception as e:
        logger.error(f"Error in enhanced depth estimation: {e}")
        return 0.2

def perform_liveness_detection(face_region, current_frame, frame_history):
    """STRICTLY ENHANCED liveness detection with multiple validation layers"""
    try:
        # Add current frame to history (managed by caller/service)
        # frame_history.append(current_frame.copy())
        
        scores = {}
        
        # Calculate individual scores
        texture_score = calculate_texture_lbp(face_region)
        motion_score = detect_motion_patterns(current_frame, frame_history)
        color_score = analyze_color_distribution(face_region)
        moire_score = detect_screen_moire(face_region)
        depth_score = calculate_face_depth_estimation(face_region)
        
        scores['texture'] = float(texture_score)
        scores['motion'] = float(motion_score)
        scores['color'] = float(color_score)
        scores['moire'] = float(moire_score)
        scores['depth'] = float(depth_score)
        
        # Weighted combination
        weights = {
            'texture': 0.08,
            'motion': 0.60,
            'color': 0.15,
            'moire': 0.10,
            'depth': 0.07
        }
        
        final_score = sum(scores[key] * weights[key] for key in scores.keys())
        
        # Rule 1: Motion is absolutely critical
        if scores['motion'] < 0.2:
            final_score = min(final_score * 0.2, 0.3)
        
        # Rule 2: Multiple indicators must pass minimum thresholds
        passing_scores = sum(1 for score in scores.values() if score > 0.4)
        if passing_scores < 2:
            final_score = min(final_score * 0.4, 0.4)
        
        # Ensure final_score is within bounds
        final_score = float(max(min(final_score, 1.0), 0.0))
        
        return final_score, scores
        
    except Exception as e:
        logger.error(f"Error in enhanced liveness detection: {e}")
        return float(0.1), {}
