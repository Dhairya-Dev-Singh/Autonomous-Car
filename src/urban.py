"""UAMC shadow controller. No serial or GPIO access."""
import argparse
import json
import math
import cv2
import numpy as np
from lane_follow.pipeline import LaneFollower


def observe(frame, depth, follower):
    lane, _ = follower.process(frame)
    hsv = cv2.cvtColor(cv2.resize(frame, (640, 360)), cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    bright = (s > 100) & (v > 110)
    red = bright & ((h < 10) | (h > 169))
    green = bright & (h > 40) & (h < 88)
    events = {}
    for mask, color in [(green, 'green'), (red, 'red')]:
        contours = cv2.findContours(mask.astype('uint8'), cv2.RETR_EXTERNAL,
                                    cv2.CHAIN_APPROX_SIMPLE)[-2]
        for c in contours:
            x, y, w, height = cv2.boundingRect(c)
            if y > 210 or not 0.72 < w / height < 1.35:
                continue
            vertices = len(cv2.approxPolyDP(c, .025 * cv2.arcLength(c, True), True))
            if color == 'red' and w >= 32 and 7 <= vertices <= 9:
                events['stop'] = True
            elif 6 <= w <= 40 and vertices >= 5:
                events['signal'] = color
    white = ((v > 180) & (s < 65))[190:290, 140:500]
    stripes = white.mean(axis=0) > .45
    events['crossing'] = int(np.diff(stripes.astype(int)).clip(0).sum()) >= 4
    if depth.shape != frame.shape[:2]:
        raise ValueError('Require RGB-aligned depth')
    roi = cv2.resize(depth, (640, 360), interpolation=cv2.INTER_NEAREST)[150:235, 250:390]
    valid = roi[np.isfinite(roi) & (roi > 0)]
    events['front'] = float(np.percentile(valid, 5)) if valid.size > .8 * roi.size else None
    events['steer'] = lane['steering_normalized'] if lane['valid'] else None
    return events


# Each segment gives seconds, normalized steering and signed preview throttle.
PLANS = {
    'roundabout': [(.5, .6, 30), (1.6, -.65, 30), (.5, .6, 30)],
    'park': [(.8, .85, -25), (.8, -.85, -25), (.25, 0, 25)],
    'pass': [(.6, -.7, 35), (.6, .7, 35), (1., 0, 40),
             (.6, .7, 35), (.6, -.7, 35)],
    'left': [(.9, -.8, 30)],
    'right': [(.9, .8, 30)],
}


class Controller:
    def __init__(self):
        self.last = None
        self.halt = False
        self.wait = 0
        self.red = False
        self.previous = set()
        self.plan = None
        self.elapsed = 0
        self.moving = False

    def step(self, t, e):
        dt = 0 if self.last is None else t - self.last
        self.last = t
        if not math.isfinite(t) or dt < 0 or dt > .25 or e.get('estop'):
            self.halt = True
        if self.moving:
            self.elapsed += dt
        self.moving = False

        def command(state, angle=0, speed=0):
            return dict(time=t, state=state, direct=f'D {round(270 * angle)} {speed}')

        if self.halt:
            return command('latched-stop')
        active = {k for k in ('stop', 'crossing') if e.get(k)}
        if active - self.previous:
            self.wait = t + 2
        self.previous = active
        if e.get('signal') in ('red', 'yellow'):
            self.red = True
        elif e.get('signal') == 'green':
            self.red = False
        distance = e.get('front')
        if distance is None or not math.isfinite(distance) or distance <= .45:
            return command('blocked-or-unknown')
        if self.red or t < self.wait or e.get('pedestrian') or e.get('moving_obstacle'):
            return command('yield')
        if 'crossing' in active and e.get('crossing_clear') is not True:
            return command('check-crossing')
        steer = e.get('steer')
        if steer is None or not math.isfinite(steer) or abs(steer) > 1:
            return command('lane-lost')
        if not self.plan and e.get('action'):
            self.plan = e['action']
            self.elapsed = 0
        if self.plan:
            if self.plan not in PLANS or e.get('path_clear') is not True:
                return command('check-path')
            remaining = self.elapsed
            for duration, angle, speed in PLANS[self.plan]:
                if remaining < duration:
                    self.moving = True
                    return command(self.plan, angle, speed)
                remaining -= duration
            if self.plan == 'park':
                self.halt = True
                return command('parked')
            self.plan = None
        return command('follow', steer, round(45 - 20 * abs(steer)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('records', help='JSONL observations or RGB-D frame paths')
    args = parser.parse_args()
    controller = Controller()
    follower = None
    with open(args.records) as stream:
        for line in stream:
            event = json.loads(line)
            if 'rgb' in event:
                follower = follower or LaneFollower()
                event.update(observe(cv2.imread(event['rgb']),
                                     np.load(event['depth'], allow_pickle=False), follower))
            print(json.dumps(controller.step(event['time'], event), allow_nan=False))


if __name__ == '__main__':
    main()
