---
title: "UAMC | Building our autonomous car"
author: "Dhairya Dev Singh"
created_at: "2026-12-22"
---

# Our autonomous car · IIT Bombay Techfest

**29 entries · 83.7 hours estimated**

I put this journal together from our build photos, dashboard screenshots, recordings and code. The times are retrospective estimates. I allocated 3.7 hours to organising and publishing the repository. I grouped the work by stage and used dates only where I had a record. The earlier dashboard and the current repository show different versions of the project.

[Watch the runs](docs/media.md) · [Parts list](BOM.csv) · [Project overview](README.md)

## 01 · What if the car could find its own way?

**Estimated time: 2 hours**

The part of UAMC that got me interested was the bend at the end of a straight. I could tell a car to turn after a few seconds, but moving the starting position would break that trick.

I wanted the camera to tell us when to turn.


![The car with the Raspberry Pi and camera support installed](docs/journal/assembled.webp)

---

## 02 · Researching lane following

**Estimated time: 3 hours**

I broke the problem into three questions.

Where are the edges of the road? Where should the car aim? How long does it take before the wheels respond? That last question ended up mattering just as much as the first two.


![Two lane edges and the target path between them](docs/journal/lane.png)

---

## 03 · Choosing the electronics

**Estimated time: 2 hours**

We split the work between a Raspberry Pi and an ESP32. The Pi handles the camera frames.

The ESP32 handles the steering servo and drive motor. That gives me a useful place to debug things because I can inspect a steering estimate before asking the wheels to move.

<img src="docs/journal/parts.webp" width="760" alt="Printed components and gears">

---

## 04 · 3D modelling the chassis

**Estimated time: 4 hours**

The layout starts with the wheels and rear axle. The large gear beside the motor takes up more room than it seems to from above.

In the 3D layout I have to leave space for the gear to rotate and for the motor to come out without dismantling the whole car.

[Browse the Car_3D archives](hardware/) · 40 individual STEP parts and two conversion reports. The filenames identify the DKS-Basic design by DukeDoks.

<img src="docs/journal/base.webp" width="440" alt="Chassis base"> <img src="docs/journal/chassis.webp" width="440" alt="Rolling chassis">

---

## 05 · Making room for steering

**Estimated time: 3 hours**

The front of the chassis has a different problem. The servo case stays put while the linkage sweeps across the frame.

The mounting holes beside the servo give us some flexibility, but the cable still has to get past the moving parts.

<img src="docs/journal/servo.webp" width="440" alt="Servo mount"> <img src="docs/journal/linkage.webp" width="440" alt="Front steering linkage">

---

## 06 · Finding a place for the camera

**Estimated time: 3 hours**

We tried a small tripod at the back of the car. It gave us a way to change the viewing angle quickly.

The trade-off shows up in almost every onboard recording. We can see a surprising amount of our own car.

<img src="docs/journal/tripod.webp" width="760" alt="Tripod and rear drive">

---

## 07 · Circuit selection

**Estimated time: 2 hours**

I drew the connections around the signals we actually need. Steering takes one output.

The motor driver has separate forward, reverse and enable lines. I left a star beside GPIO26 because the original firmware still calls that connection unconfirmed.

![Circuit layout with the Pi, ESP32, motor driver, servo, converter and cutoff](docs/journal/circuit.webp)

*Concept layout. Check power connections and pin assignments against the hardware before wiring.*

[ESP32 signal map](docs/journal/circuit.svg)


---

## 08 · Fitting the electronics

**Estimated time: 3 hours**

Once the boards were inside the chassis, the yellow battery connector and the wires took up a good chunk of the remaining space. The blue driver board sits down inside the tray.

I wanted to keep its terminals accessible with a screwdriver even after fitting the motor.

<img src="docs/journal/driver.webp" width="440" alt="Motor driver"> <img src="docs/journal/wiring.webp" width="440" alt="Terminal wiring">

---

## 09 · Soldering the motor leads

**Estimated time: 1 hour**

The two solder tabs sit right beside the rear support. Looking at the close-ups, I can see why the wire route matters here.

A loop of loose wire has very little room before it reaches the gears.

<img src="docs/journal/red.webp" width="293" alt="Red lead"> <img src="docs/journal/black.webp" width="293" alt="Black lead"> <img src="docs/journal/terminals.webp" width="293" alt="Completed motor connections">

---

## 10 · Sorting out the ESP32 pins

**Estimated time: 3 hours**

The underside of the board is much harder to read once the jumpers are on. I used the firmware pin list as a reference for the harness.

A photo of the header helps with orientation, but it still takes a continuity check to confirm the other end.

<img src="docs/journal/header.webp" width="760" alt="Controller header">

---

## 11 · Setting up the Raspberry Pi

**Estimated time: 3 hours**

I wanted a way to work on the camera without needing the motor controller plugged in. The setup uses a Python virtual environment with access to system packages, OpenCV for the frames and NumPy and SciPy for the lane calculations.

The [Pi setup notes](docs/lane-following.md) keep the commands together.

<img src="docs/journal/assembled.webp" width="760" alt="Assembled Raspberry Pi and cooler">

---

## 12 · Getting a picture from the RealSense

**Estimated time: 3 hours**

The first useful output was just a colour image. There are two ways to get one in our preview, through the Linux video device or through the RealSense SDK.

I kept RGB and depth separate in my notes because a colour recording alone cannot tell me how far away an obstacle was.


![Forward camera view approaching a marked crossing](docs/journal/track.webp)

---

## 13 · Our first driving page

**Estimated time: 3 hours**

On 9 December the dashboard had manual and automatic buttons, a steering slider and a speed limit of 30%. One screenshot shows 86° on the slider.

What caught my eye was the green line on the right while the page warned that it could not find both boundaries.

<img src="docs/journal/controls.webp" width="760" alt="Early driving controls">

---

## 14 · Drawing a path between two lines

**Estimated time: 4 hours**

On a straight section the blue and orange lines follow the tape quite closely. The green line joins the estimated centres.

I like this frame because the seam across the floor is obvious too. A detector looking for bright edges has plenty of other things to pick up.

![Practice straight with both edges and the estimated centre.](docs/journal/lane.png)

*Practice straight with both edges and the estimated centre.*

---

## 15 · Taking the first bend

**Estimated time: 3 hours**

The 13 December clip starts with both boundaries visible. A second in, the left edge bends sharply and the green path changes direction above the front wheels.

I kept this frame because a steering target near the bumper and one farther ahead would give very different answers.

![13 December · looking into the bend from behind the chassis.](docs/journal/turn.png)

*13 December · looking into the bend from behind the chassis.*

---

## 16 · Where the lane disappears

**Estimated time: 3 hours**

At about five seconds in the 12:48 recording, the label reads NONE and the camera is looking at the floor beyond the mat. That frame alone cannot tell me whether the detector lost the line first or the car had already steered wide.

I need the preceding frames and matching commands.


![12:48 run at five seconds with the lane indicator reading NONE](docs/journal/lane-loss.png)

---

## 17 · Comparing the second run

**Estimated time: 3 hours**

The 12:37 recording gave me another example. Around eleven seconds the overlay says PARTIAL.

By roughly seventeen and a half seconds it says NONE. I want to keep these transitions in the replay set because a still from the straight section makes the problem look solved.


![12:37 run with only partial lane coverage](docs/journal/partial.png)

---

## 18 · Trying YOLO segmentation

**Estimated time: 3 hours**

The short Raspberry Pi clips show the same patch of track with different overlays. With the coloured mask visible I can see patches on the floor outside the lane.

Switching back to the plain image makes it easier to tell which marks belong to the track.


![Segmentation overlay on the indoor track](docs/journal/segmentation.png)

---

## 19 · Masking our own car

**Estimated time: 2 hours**

I used the dashboard view to see how much of the image we could actually use. The detection band runs from 35% to 70% of the frame height.

A purple polygon cuts around the electronics that stick into that band. Moving the tripod means revisiting both settings.

<img src="docs/journal/mask.webp" width="760" alt="Vehicle exclusion mask">

---

## 20 · Choosing the right lane

**Estimated time: 2 hours**

The arena has more markings than our practice loop. In the right-lane preview, cyan and amber points mark the selected pair and green points show the target.

I find the points easier to inspect than a solid mask when a second line branches away.

<img src="docs/journal/dashboard.webp" width="760" alt="Recorded dashboard replay">

---

## 21 · Why the preview felt slow

**Estimated time: 4 hours**

One screenshot showed 428.6 ms of inference and 2.2 processed frames per second. Another showed 427.5 ms and 2.3 FPS.

At an illustrative 0.5 m/s the car would travel about 21 cm during 428 ms. That calculation made the delay much easier for me to picture.

<img src="docs/journal/latency.webp" width="760" alt="Inference timing">

---

## 22 · Two different serial errors

**Estimated time: 3 hours**

The earlier screenshot says the firmware identity did not match DIRECT_V1. Six minutes later the page shows an input/output write error.

I kept both messages because one concerns the reply we expected and the other concerns writing to the device. Neither screenshot confirms a successful fix.


![Dashboard showing the write error below the timing panel](docs/journal/latency.webp)

---

## 23 · What happens when messages stop?

**Estimated time: 3 hours**

I went back to the [ESP32 protocol](firmware/README.md). The firmware stops driving after 250 ms without a fresh command. Our slower inference snapshots exceeded that window.

Sending just one command per processed frame would leave gaps. Repeating an old command blindly would hide the stale camera data.


![Signal path from the Raspberry Pi to the ESP32 and driver](docs/journal/circuit.svg)

---

## 24 · The checkerboard in simulation

**Estimated time: 3 hours**

The simulator starts with a checkerboard right across the road. At node 263 the display reads LOST despite the two white edges beyond the squares.

This gave me a very specific scene to revisit when changing how the detector chooses lane points.

![Simulator · checkerboard at node 263.](docs/journal/checker.png)

*Simulator · checkerboard at node 263.*

---

## 25 · Looking at the crossing

**Estimated time: 3 hours**

This recording has a small car on the left, a striped crossing ahead and a parking marker farther up the road. The overlay reads MANUAL and zero throttle.

I can use it to check where the boxes land, but it does not show an autonomous stop.

![Manual preview · crossing and parking marker.](docs/journal/crossing.png)

*Manual preview · crossing and parking marker.*

<img src="docs/journal/track.webp" width="760" alt="Unannotated crossing">

---

## 26 · The arena through our camera

**Estimated time: 4 hours**

In the arena clip the display reads AUTO DRIVE. There is a fork in the white markings on the right and the coloured contours spread well outside the selected path.

I kept this view beside the practice turn because the extra markings change what counts as a plausible lane.

![Arena run · lane selection at a fork.](docs/journal/arena.png)

*Arena run · lane selection at a fork.*

---

## 27 · Going back to a simpler detector

**Estimated time: 3 hours**

The newer repository includes a [LaneAssist baseline](docs/lane-following.md). It looks for brightness peaks along rows and fits curves through groups of points.

In the documented replay, 80 of 300 frames passed its confidence check. I still need labelled frames to know how many paths were actually right.


![Unannotated track frame for the LaneAssist replay](docs/journal/plain.png)

---

## 28 · What I took away from UAMC

**Estimated time: 2 hours**

Reaching the semifinals at IIT Bombay was a highlight. The clip I keep coming back to is the one where BOTH becomes NONE.

For the next run I want the image, steering request and ESP32 reply on the same timeline. The [offline controller](docs/urban.md) gives us a place to examine decisions while parking, passing and roundabouts are still scripted.

![Onboard recording from the arena](docs/journal/arena-run.png)

---

## 29 · Setting up the GitHub repository

**Estimated time: 3.7 hours**

I wanted someone opening the repo to be able to follow the build from the first printed part to the camera view on the track. I put the Pi code in `src/`, the ESP32 sketch in `firmware/` and the recordings alongside the build notes in `docs/`.

I brought the replay work onto `main`, added the [parts list](BOM.csv) and linked the [recordings](docs/media.md) from the README. Renaming the journal to `JOURNAL.md` meant updating the links too. The screenshot shows the repository just after that rename.

![GitHub repository on 22 December with one branch and the renamed journal](docs/journal/github.webp)
