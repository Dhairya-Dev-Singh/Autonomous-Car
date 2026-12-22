---
title: "Building our autonomous car"
author: "Dhairya Dev Singh"
description: "Using Raspberry pi and ESP32 to build a car for iT Bombay Techfest – there are 29 entries and an estimated 81.7 hours worked."
created_at: "2026-12-22"
---

# December 22: Retrospective · What if the car could drive by itself?

> Using Raspberry pi and ESP32 to build a car for iT Bombay Techfest – there are 29 entries and an estimated 81.7 hours worked.

One section of UAMC particularly interested me – I could instruct a car to turn after a couple of seconds. However, repositioning the car disrupted this.

I wanted the camera to indicate when to turn.

![Car with Raspberry pi and camera](docs/journal/assembled.webp)

**Total time spent: 2 hours**

# December 22: Retrospective · Researching lane tracking

I identified three key areas to investigate:

- Where are the road edges?
- What should the car point to?
- How quickly do the car wheels react to a steering instruction?

Later I realised that the third of these was as important as the first two.

![Two road edges and centralised target](docs/journal/lane.png)

**Total time spent: 3 hours**

# December 22: Retrospective · Selecting components

I divided tasks between two devices – the Raspberry pi analyses camera images and the ESP32 controls the car’s steering and drive. This allows me to check a proposed steering action before sending it to the car wheels to execute.

![Printed parts and gears](docs/journal/parts.webp)

**Total time spent: 2 hours**

# December 22: Retrospective · Modelling the car

The wheel assembly and rear axle form the basis of the car model. However, a large gear close to the motor occupies more space than appears from above.

Space has been provided for both rotation of this gear and for the motor to extend from within. [View Car_3D models and two conversion reports – file names indicate their contents.](hardware/)

![Base](docs/journal/base.webp)

![Rolling car](docs/journal/chassis.webp)

**Total time spent: 4 hours**

# December 22: Retrospective · Providing space for steering

At the front of the car, the servo remains fixed and a bar swings across the car. Fortunately there are holes either side of the servo to provide some adaptability – but the wiring must pass under this swinging bar.

![Servo](docs/journal/servo.webp)

![Steering bar](docs/journal/linkage.webp)

**Total time spent: 3 hours**

# December 22: Retrospective · Positioning the camera

Initially I tried to attach a small tripod to the back of the car. This allows me to easily re-orientate the camera. However, almost all videos taken show a considerable amount of our car – so there is a compromise to be made.

![Tripod and rear drive](docs/journal/tripod.webp)

**Total time spent: 1 hour**

# December 22: Retrospective · Choosing circuits

Connections were organised to utilise only those signals required. Steering uses one of these.

The motor driver provides three lines – for forward, reverse and to activate the motor.

![Circuit incorporating Raspberry pi, ESP32, motor driver, servo and converter (and cut-off)](docs/journal/circuit.webp)

[ESP32 signal connections](docs/journal/circuit.svg)

**Total time spent: 2 hours**

# December 22: Retrospective · Installing components

After putting the components into the car, both the yellow power connection and wires occupied a considerable amount of space. The blue motor controller then fits into a slot in the car.

I also wanted to retain easy access to the controller’s connections (for use with a screwdriver) even after fitting the drive.

![Motor controller](docs/journal/driver.webp)

![Connections](docs/journal/wiring.webp)

**Total time spent: 3 hours**

# December 22: Retrospective · Soldering motor connections

The two soldering points are adjacent to the rear of the car – and I can see why. There is very little space for a length of wire to reach the gears.

![Red wire](docs/journal/red.webp)

![Black wire](docs/journal/black.webp)

![Motor connections](docs/journal/terminals.webp)

**Total time spent: 1 hour**

# December 22: Retrospective · ESP32 pins

With the connectors fitted, the bottom of the ESP32 is less easy to interpret. I used the list of pins recognised by the firmware to help identify connections. A picture of the connector also proved helpful, but I still needed to test continuity to verify the far end.

![Controller connector](docs/journal/header.webp)

**Total time spent: 3 hours**

# December 22: Retrospective · Raspberry pi

To avoid having to connect the motor controller when working on the camera, I created a Python ‘virtual’ environment which grants access to both system and additional packages. OpenCV is used to process camera images and NumPy and SciPy are used for analysing lanes.

[Notes on Raspberry pi set-up](docs/lane-following.md)

![Assembled Raspberry pi and cooling unit](docs/journal/assembled.webp)

**Total time spent: 3 hours**

# December 22: Retrospective · Obtaining images from RealSense

Initially I obtained a colour image – there are two methods of doing this: using the Linux video interface and using the RealSense software development kit.

I separated RGB and depth information as a colour image does not provide information regarding distances to objects.

![Approaching a marked road crossing](docs/journal/track.webp)

**Total time spent: 3 hours**

# December 9: Our first drive

On the 9th December both manual and AUTO modes were available along with a steering control and maximum speed of 30%. One image shows 86° on the steering control.

Of particular interest was a green line on the right hand side of the screen whilst being informed that both road edges could not be recognised.

![Early drive controls](docs/journal/controls.webp)

**Total time spent: 3 hours**

# December 22: Retrospective · Drawing between road edges

On sections of straight road both blue and orange lines follow the road tape well. The green line connects estimated mid-points. I especially liked this image as I could also recognise the floor joint. A light edge recognition function identifies many items besides the road edges.

![Both road edges and centre line estimates](docs/journal/lane.png)

**Total time spent: 4 hours**

# December 13: Taking the first turn

Both road edges are recognised initially. However, just one second later the left edge makes a sharp turn and the green line alters direction above the front of the car.

I retained this image as if a steering instruction were sent both close to and further away from the front of the car then very different responses would occur.

![13th December – viewing into a turn from behind](docs/journal/turn.png)

**Total time spent: 3 hours**

# December 13: When the lane is lost

Around 5 seconds into the 12.48 minute video, ‘NONE’ appears and the camera is pointing at the floor beyond a mat. Alone this does not inform me whether the line was lost before, or if the car had already turned wide. Both prior images and associated commands will be needed.

![12.48 minute video – 5 seconds in (lane indicator: NONE)](docs/journal/lane-loss.png)

**Total time spent: 3 hours**

# December 13: Comparing second run

Another example was obtained from the 12.37 minute video. Around 11 seconds in ‘PARTiAL’ appears. Later – around 17.5 seconds – ‘NONE’ appears. Again I want to retain these images as a static image from a straight section makes it appear that the issue has been overcome.

![12.37 minute video – partially recognised lane](docs/journal/partial.png)

**Total time spent: 3 hours**

# December 22: Retrospective · Trying YOLO

Short Raspberry pi videos show the same area of track but with different overlays. With the coloured overlay I can recognise areas on the floor outside the recognised track area. Switching back to the non-overlaid image makes it easier to recognise which items are part of the track.

![Segmentation overlay – indoor track](docs/journal/segmentation.png)

**Total time spent: 3 hours**

# December 16: Masking our car

Again using the dashboard I saw how much of an image could be utilised. The line detection spans from 35% to 70% of the image height. A purple shape encloses the parts of the components which intrude into this area. When re-positioning the camera tripod I re-checked these.

![Car exclusion mask](docs/journal/mask.webp)

**Total time spent: 2 hours**

# December 16: Choosing lanes

More markings are present in the real competition area than in our test area. Cyan and amber circles identify the chosen road edges and green circles identify where the car should point.

I found it easier to recognise these than to analyse a coloured mask especially where a second road line diverges from the main line.

![Dashboard replay](docs/journal/dashboard.webp)

**Total time spent: 2 hours**

# December 16: Why the preview seemed slow

One image indicated that inference was taking 4286 ms and 22 frames were analysed per second. Another indicated 4275 ms and 23 frames/sec. At a typical speed of 0.5 metres per second the car would move around 21cm during 428ms – making it much easier to appreciate the delay.

![Inference](docs/journal/latency.webp)

**Total time spent: 4 hours**

# December 16: Two distinct serial problems

Earlier, ‘Firmware not recognised – DiRECT_V1’ appeared. Then, six minutes later, an ‘input/output’ write error is shown. As mentioned previously, both messages relate to different aspects – one relates to the response we expected and the other to sending information to the device. Neither confirms that a problem has been resolved.

![Dashboard showing write error beneath inference information](docs/journal/latency.webp)

**Total time spent: 3 hours**

# December 22: Retrospective · Messages not received

Returning to the [ESP32 specification](firmware/README.md) I learnt that the firmware halts providing steering commands after 250 ms where no new command is received. My slower images exceeded this period.

If only one command was sent per analysed image then periods would occur when no command was sent. Sending an old command would obscure old camera information.

![Signal flow from Raspberry pi to ESP32 and motor controller.](docs/journal/circuit.svg)

**Total time spent: 3 hours**

# December 22: Retrospective · Checkerboard

At the start of a simulation the road is covered with a checkerboard pattern. However, at node 263 ‘LOST’ is displayed even though there are two white road edges beyond the checkers. This allowed me to re-examine how the line recognising function selects road points when modifying my approach.

![Simulator – checkerboard at node 263](docs/journal/checker.png)

**Total time spent: 3 hours**

# December 22: Retrospective · Examining a road crossing

A small car is on the left and ahead there is a striped road crossing. Further up the road there is a parking sign. The dashboard indicates MANUAL mode and zero throttle.

Whilst allowing me to re-examine where recognised areas are positioned, this does not show autonomous stopping.

![Manual preview – road crossing and parking sign](docs/journal/crossing.png)

![Unlabelled road crossing](docs/journal/track.webp)

**Total time spent: 3 hours**

# December 16: Arena viewed by our car

At the start of this arena video, ‘AUTO DRiVE’ is shown. To the right there is a split in the white road markings and the coloured lines extend well beyond the recognised road area. I saved this image (and a further turn image) as additional road markings affect what constitutes an acceptable road area.

![Arena – road area selection at split](docs/journal/arena.png)

**Total time spent: 4 hours**

# December 22: Retrospective · Returning to a basic line recogniser

A new version of our project contains a [LaneAssist](docs/lane-following.md) which identifies bright areas along horizontal lines and then fits curves to sets of these points. In the recorded analysis 80 out of 300 images passed this test – however, I still require labelled images to determine how many of these were correct.

![Unlabelled track image for LaneAssist analysis](docs/journal/plain.png)

**Total time spent: 3 hours**

# December 22: Retrospective · Lessons learnt

Making it to the semi-finals at iT Bombay was a proud moment. One video that I frequently re-watch is where BOTH becomes NONE.

For a subsequent run I wish to have the video, steering command and ESP32 response all displayed in synchronisation. Whilst parking, crossings and roundabouts are still pre-programmed, the [offline controller](docs/urban.md) provides a location to analyse decisions.

![On-board arena video](docs/journal/arena-run.png)

**Total time spent: 2 hours**

# December 22: Creating a GitHub site

I wanted to allow others to follow our progress from initial printed components through to the camera view on the test track. Raspberry pi code is in the ‘src/’ directory and ESP32 code in ‘firmware/’. Video recordings are stored in the same folder as the project notes – both in the ‘docs/’ directory.

I added my analysis files to the ‘main’ branch and included both a [parts list](BOM.csv) and links to the [video recordings](docs/media.md) in the README. As mentioned, I renamed the journal file to ‘JOURNAL.md’ and so updated relevant links. The screenshot shows the state of the site immediately following this renaming.

[View GitHub site](https://github.com/Dhairya-Dev-Singh/Autonomous-Car) (22nd December – one branch and renamed journal) .

![GitHub site](docs/journal/github.webp)

[Watch runs](docs/media.md) | [Parts list](BOM.csv) | [Project summary](README.md)

**Total time spent: 3.7 hours**
