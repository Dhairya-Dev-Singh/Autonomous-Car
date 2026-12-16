"""Camera-independent BFMC lane detection and steering estimates (no actuators)."""
from pathlib import Path
import logging
import cv2
import numpy as np
from .vendor.detect import LaneDetection
from .vendor.lanekeeping import LaneKeeping

DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / 'configs/laneassist.ini'


class LaneFollower:
    def __init__(self, config=DEFAULT_CONFIG, top=0.35, bottom=0.70,
                 threshold=170, lighting=False):
        if not 0 <= top < bottom <= 1 or bottom - top < 0.1:
            raise ValueError('ROI must span at least 10% of the image')
        if not 0 <= threshold <= 255:
            raise ValueError('threshold must be 0..255')
        if not Path(config).is_file():
            raise FileNotFoundError(config)
        self.top, self.bottom = top, bottom
        self.threshold, self.lighting = threshold, lighting
        self.lk = LaneKeeping(848, 480, logging.getLogger(__name__), '455', config)
        self.ld = LaneDetection(848, 480, '455', self.lk, config)
        # The crop is the whole analysis region: sample all of it, not just half.
        for engine in (self.lk, self.ld):
            engine.config['LANE_DETECT']['bottom_perc_455'] = '0.95'
            engine.choose_455()
        self.lk.get_error_weights = range(self.lk.real_slices)
        self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

    def process(self, frame):
        if frame is None or frame.ndim != 3 or frame.shape[2] != 3 or frame.shape[0] < 20:
            raise ValueError('Expected a BGR camera image')
        h, w = frame.shape[:2]
        y0, y1 = int(h * self.top), int(h * self.bottom)
        crop = cv2.resize(frame[y0:y1], (848, 480))
        if self.lighting:
            lab = cv2.cvtColor(crop, cv2.COLOR_BGR2LAB)
            lab[:, :, 0] = self.clahe.apply(lab[:, :, 0])
            crop = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        # Manual threshold remains authoritative; upstream adaptation is reset per frame.
        self.ld.minimum = self.ld.square_pulses_min_height = self.threshold
        result = self.ld.lanes_detection(crop)
        left = result['left_coef'] is not None and result['trust_left']
        right = result['right_coef'] is not None and result['trust_right']
        valid = bool(result['trust_lk'] and (left or right))
        angle = None
        if valid:
            angle, crop = self.lk.lane_keeping(result)
            angle = float(angle)
            valid = bool(np.isfinite(angle))
        if not valid:
            angle = None
            self.lk.last_angle = self.lk.angle = 0.0
            self.lk.steer_value_list.clear()
        overlay = frame.copy()
        overlay[y0:y1] = cv2.resize(crop, (w, y1-y0))
        status = 'BOTH' if left and right else 'LEFT' if left else 'RIGHT' if right else 'NONE'
        data = dict(valid=valid, boundaries=status, steering_deg=angle,
                    steering_normalized=angle / self.lk.max_lk_steer if valid else None,
                    left_confidence=float(result['l_perc']), right_confidence=float(result['r_perc']))
        label = f"PREVIEW {status} steer={angle:.1f}" if valid else f"PREVIEW {status} NO RELIABLE STEERING"
        cv2.rectangle(overlay, (0,y0), (w-1,y1-1), (255,255,0), 2)
        cv2.putText(overlay, label, (10,25), cv2.FONT_HERSHEY_SIMPLEX, .6, (0,255,255), 2)
        return data, overlay
