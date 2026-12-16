"""Preview live RGB or replay a video. Never opens an ESP32/serial port."""
import argparse
import json
from pathlib import Path
import time
import cv2
from .pipeline import LaneFollower, DEFAULT_CONFIG


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', default='realsense', help='realsense, /dev/video4, camera index, or video path')
    p.add_argument('--config', default=str(DEFAULT_CONFIG))
    p.add_argument('--top', type=float, default=.35)
    p.add_argument('--bottom', type=float, default=.70)
    p.add_argument('--threshold', type=int, default=170)
    p.add_argument('--lighting', action='store_true', help='Enable local contrast correction')
    p.add_argument('--headless', action='store_true')
    p.add_argument('--frames', type=int, default=0, help='0 means until EOF/quit')
    p.add_argument('--output', type=Path, help='Annotated mp4 (and per-frame JSONL beside it)')
    args = p.parse_args()
    if args.frames < 0:
        p.error('--frames must be nonnegative')
    follower = LaneFollower(args.config, args.top, args.bottom, args.threshold, args.lighting)
    cap = pipeline = writer = log = None
    count = valid = 0
    started = time.monotonic()
    try:
        if args.source == 'realsense':
            import pyrealsense2 as rs
            import numpy as np
            pipeline = rs.pipeline()
            config = rs.config()
            config.enable_stream(rs.stream.color, 848, 480, rs.format.bgr8, 30)
            pipeline.start(config)
        else:
            source = int(args.source) if args.source.isdigit() else args.source
            cap = cv2.VideoCapture(source)
            if not cap.isOpened():
                raise RuntimeError(f'Cannot open camera/video: {args.source}')
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            log = args.output.with_suffix('.jsonl').open('w')
        while not args.frames or count < args.frames:
            if pipeline:
                color = pipeline.wait_for_frames(5000).get_color_frame()
                if not color:
                    raise RuntimeError('No RGB frame received')
                frame = np.asanyarray(color.get_data())
            else:
                ok, frame = cap.read()
                if not ok:
                    if args.source.isdigit() or args.source.startswith('/dev/'):
                        raise RuntimeError('Camera stopped delivering frames')
                    break
            before = time.monotonic()
            data, overlay = follower.process(frame)
            data.update(frame=count, processing_ms=(time.monotonic()-before)*1000)
            count += 1
            valid += int(data['valid'])
            if log:
                log.write(json.dumps(data, allow_nan=False)+'\n')
                if writer is None:
                    fps = cap.get(cv2.CAP_PROP_FPS) if cap else 30
                    fps = fps if 0 < fps <= 240 else 30
                    writer = cv2.VideoWriter(str(args.output), cv2.VideoWriter_fourcc(*'mp4v'), fps,
                                             (overlay.shape[1], overlay.shape[0]))
                    if not writer.isOpened():
                        raise RuntimeError('Cannot create output video')
                writer.write(overlay)
            if not args.headless:
                cv2.imshow('BFMC lane preview - Q to quit', overlay)
                if cv2.waitKey(1) & 255 == ord('q'):
                    break
        if count == 0:
            raise RuntimeError('Source contained no readable frames')
        print(json.dumps(dict(frames=count, valid_frames=valid,
                              wall_fps=round(count/(time.monotonic()-started),2), motor_control=False)))
    finally:
        if cap is not None: cap.release()
        if pipeline is not None: pipeline.stop()
        if writer is not None: writer.release()
        if log is not None: log.close()
        if not args.headless: cv2.destroyAllWindows()

if __name__ == '__main__':
    main()
