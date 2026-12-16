import unittest
import cv2
import numpy as np
from lane_follow.pipeline import LaneFollower


def road(shift=0, curve=0, single=False, brightness=255):
    frame = np.zeros((480,848,3),np.uint8)
    y = np.arange(480)
    for side in ((-1,) if single else (-1,1)):
        x = 424 + shift + curve * ((480-y)/480)**2 + side*(85+105*y/480)
        cv2.polylines(frame,[np.column_stack((x,y)).astype(np.int32)],False,(brightness,)*3,8)
    return frame


def settle(follower, frame):
    for _ in range(5):
        data, _ = follower.process(frame)
    return data


class LaneTests(unittest.TestCase):
    def test_center_and_offset_direction(self):
        for shift in (-60,0,60):
            d = settle(LaneFollower(top=0,bottom=1),road(shift=shift))
            self.assertTrue(d['valid'])
            self.assertAlmostEqual(np.sign(d['steering_deg']),np.sign(shift))

    def test_curves(self):
        for bend in (-70,70):
            d = settle(LaneFollower(top=0,bottom=1),road(curve=bend))
            self.assertTrue(d['valid'])
            self.assertEqual(np.sign(d['steering_deg']),np.sign(bend))
            self.assertLessEqual(abs(d['steering_normalized']),1)

    def test_loss_and_reacquisition(self):
        f = LaneFollower(top=0,bottom=1)
        self.assertTrue(settle(f,road(shift=60))['valid'])
        d,_ = f.process(np.zeros((480,848,3),np.uint8))
        self.assertFalse(d['valid'])
        self.assertIsNone(d['steering_deg'])
        self.assertTrue(settle(f,road())['valid'])

    def test_manual_threshold(self):
        frame=road(brightness=150)
        self.assertFalse(settle(LaneFollower(top=0,bottom=1,threshold=200),frame)['valid'])
        self.assertTrue(settle(LaneFollower(top=0,bottom=1,threshold=100),frame)['valid'])

    def test_vehicle_excluded(self):
        frame=np.zeros((960,848,3),np.uint8)
        frame[:480]=road()
        frame[480:]=255
        self.assertTrue(settle(LaneFollower(top=0,bottom=.5),frame)['valid'])

    def test_invalid_inputs(self):
        for bounds in ((.7,.4),(0,1.1),(.5,.51)):
            with self.assertRaises(ValueError): LaneFollower(top=bounds[0],bottom=bounds[1])
        with self.assertRaises(ValueError): LaneFollower().process(None)

if __name__ == '__main__': unittest.main()
