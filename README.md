# Forepaw Treadmill

**Multi-camera video acquisition and closed-loop control of forelimb behaviour in mice**

![Python](https://img.shields.io/badge/Python-3.10-3776AB)
![OpenCV](https://img.shields.io/badge/OpenCV-4.6-5C3EE8)
![Arduino](https://img.shields.io/badge/Arduino-C%2B%2B-00878F)
![Linux](https://img.shields.io/badge/Linux-V4L2-34495E)
[![License](https://img.shields.io/badge/License-GPL%20v2-blue)](LICENSE)

## Overview

The forepaw treadmill records left and right forepaw movements while a mouse turns a wheel freely or follows a motor-driven wheel. Python coordinates video recording, trial timing and communication with Arduino controllers. Depending on the task, the controller drives the wheel, operates a reward pump, detects licks, applies resistance or sends a trial marker to external equipment.

Two tasks illustrate how movement can change the course of a trial. In the video-based reward task, the mouse must move the wheel and then pause before the pump command is sent. In the resistance task, the controller waits for a pause followed by movement before engaging the brake.

[Setup](#getting-started) · [Video acquisition](#opencv-video-acquisition) · [Movement detection](#closed-loop-movement-detection) · [Hardware](#hardware-integration) · [Session data](#session-data-and-timing) · [Kinematics](#quantifying-forepaw-movements)

## Choosing a task

The links below point to the task launchers. Review [hardware and firmware compatibility](#before-running-a-task) before starting a session.

| Experiment | Launcher | Control signal |
| --- | --- | --- |
| Free wheel | [Timed trials](run_freewheel_task.py) | Serial trial triggers alongside behavioural video |
| Free wheel with video feedback | [Movement-contingent reward](run_freewheel_associated_reward_task.py) or [resistive torque](run_freewheel_break_task.py) | Horizontal image motion in two regions |
| Free wheel with optical sensor | [Movement-contingent reward](run_freewheel_associated_reward_task_with_motion_sensor.py) or [random reward](run_freewheel_random_reward_task_with_motion_sensor.py) | Direct wheel displacement and lick counts, with video recorded separately |
| Motor-driven wheel | [Four motor conditions](run_forcedwheel_4tasks.py) | Forward, backward, fast and slow motor commands. See the compatibility notes below. |
| Motor-driven wheel with reward | [Associated reward](run_forcedwheel_associated_reward_task.py) or [random reward](run_forcedwheel_random_reward_task.py) | Wheel and pump commands with lick monitoring |
| Open field | [Single-camera recording](run_openfield_task.py) | Timed trial triggers and a 30 fps video setting |

## Getting started

The [Linux environment](environment_linux.yml) pins Python 3.10.6, OpenCV 4.6.0, NumPy 1.22.3 and FFmpeg 4.2.2. The task scripts also import pySerial and SciPy. The optical-flow and brake modules use the third-party `path` package. These three packages are absent from the environment file. The additional install command below is a suggested starting point. Check that the installed `path` version provides `Path.abspath()` for the older scripts.

```bash
git clone git@github.com:monzilur/forepaw_treadmill.git
cd forepaw_treadmill
conda env create -f environment_linux.yml
conda activate forepaw_treadmill
python -m pip install pyserial scipy path
python -c "import cv2, numpy, scipy, serial, path; print(cv2.__version__)"
```

### Check the cameras before connecting task hardware

Use a Linux desktop with access to the video devices. The examples below assume left, right and front camera IDs of `0`, `4` and `2`. Confirm the mapping on your rig by covering one lens at a time. Press **Esc** in the preview window to exit.

```bash
# Preview one camera
python camera_test.py 0

# Preview three cameras in left, right, front argument order
python camera_test_multiCamera.py 0 4 2
```

The [three-camera preview](camera_test_multiCamera.py) places two 320 × 240 views above a 640 × 360 front view. It requests 30 fps and refreshes the display roughly every 100 ms. [get_camera_info.py](get_camera_info.py) probes indices 0, 2, 4, 6 and 8.

Benchmark the paired cameras in a temporary directory. [test_fps.py](test_fps.py) writes a fixed filename, `video.mkv`, which also exists in the repository.

```bash
repo_dir="$PWD"
test_dir="$(mktemp -d)" &&
  (cd "$test_dir" && python "$repo_dir/test_fps.py" 0 4) &&
  printf 'Test recording saved under %s\n' "$test_dir"
```

The benchmark requests **204 fps** and counts 2,000 iterations in which at least one camera reports a successful grab. Use the printed `Frame rate` as a throughput estimate. Inspect both halves of the test video for missed or repeated images. The benchmark stacks views vertically, whereas the main recorder places them side by side.

## OpenCV video acquisition

[webcamvideostream.py](forced_wheel_task/webcamvideostream.py) opens the cameras through OpenCV's Linux Video4Linux2 backend, `cv2.CAP_V4L2`. It requests MJPEG from the devices and uses `cv2.VideoWriter` with the `x264` codec to save Matroska video.

| Stream | Default setting | Recording behaviour |
| --- | --- | --- |
| [Left and right](forced_wheel_task/camera_record.py) | 320 × 240 per camera at 200 fps | The capture thread combines both images into one 640 × 240 frame when the requested dimensions are accepted. |
| [Optional front view](forced_wheel_task/camera_record_no_threading.py) | 640 × 480, paced at 10 fps | A separate process records a wider view when enabled by the launcher. |
| Live preview | Approximately 10 updates/s | The display reads the latest image from the capture thread independently of disk recording. |

For every pair, the capture thread calls `grab()` on **both** cameras before calling `retrieve()` on either. This keeps the two grab calls close together while deferring image decoding. If both retrievals succeed, `cv2.hconcat` joins the images in camera-ID order and the writer saves the pair.

**Timing matters.** The cameras are paired in software. A shared output frame does not guarantee simultaneous exposures. The 200 fps setting corresponds to a nominal 5 ms interval. Use the timing log to measure the interval achieved on your rig.

## Closed-loop movement detection

```mermaid
flowchart TD
    A[Left and right cameras] --> B[Paired OpenCV frames]
    B --> C[Video and timing log]
    B --> D[Masked optical flow]
    D --> E[Run then pause]
    D --> F[Pause then run]
    E --> G[Reward pump]
    F --> H[Wheel brake]
    I[ADNS3080 displacement] --> J[Sustained forward movement]
    J --> G
```

### Video feedback with Farnebäck optical flow

[The video feedback module](freewheel_reward_task/camera_record_reward_task.py) converts the combined image to greyscale and calls `cv2.calcOpticalFlowFarneback` on successive sampled images. It computes a signed movement signal by subtracting the mean horizontal flow in a second region from the mean in the first.

$$
s_t = \operatorname{mean}_{R_0}(u_t) - \operatorname{mean}_{R_1}(u_t)
$$

Here, $u_t$ is horizontal displacement in pixels between the two images. The sign depends on camera order and mask placement. Converting this signal to physical speed requires a spatial calibration and the elapsed time between samples.

The code uses a pyramid scale of 0.5, three levels, a 15-pixel window, three iterations, a polynomial neighbourhood of 5 and a Gaussian standard deviation of 1.2. Every fifth loop iteration, the recorder copies its rolling buffer into shared memory for the task process.

| Task | Decision rule in the supplied code |
| --- | --- |
| [Reward](freewheel_reward_task/reward_task.py) | Over 600 samples, sum positive and negative values separately. Once either directional sum reaches a magnitude of 1,200, wait until more than 90% of the last 30 samples have magnitude below 0.5, then issue the reward command. |
| [Brake](freewheel_break_task/ems_break_script.py) | Wait until more than 90% of 30 samples have magnitude below 0.5. Once more than 90% reach or exceed 0.5 in magnitude, send the selected brake command. |

**Configure the masks first.** Replace the local `mask.npy` path in the feedback module with your own two Boolean masks. For the default paired frame, use shape `(2, 240, 640)` in region, row, column order. Check that both regions contain pixels and follow the intended wheel surfaces. The flow loop can sample the same frame more than once, so a 600-sample buffer has no guaranteed duration.

### Direct wheel measurement with the ADNS3080

The [motion-sensor task](freewheel_reward_task/reward_task_with_motion_sensor.py) uses displacement from an SPI optical sensor to decide when to deliver a reward. The cameras continue recording, and this task needs no image masks.

The movement-contingent variant keeps 80 displacement samples, assuming 25 ms per sample for a nominal two-second window. It clips negative values to zero for a three-sample moving sum. The pump command requires positive filtered motion throughout the window and a **signed sum above 50 counts** in the original data. The controller then clears the buffer. Confirm the actual window duration from the device timestamps.

## Hardware integration

The task launcher runs video acquisition and behavioural control in separate Python processes. In the paired recording path, a shared integer signals initialisation (`5`), camera ready (`4`), start (`0`) and stop (`1`). The [serial interface](freewheel_reward_task/arduinocommunication.py) uses pySerial at **115,200 baud** by default and reads incoming data on a background thread.

### Controllers and connections

Each row describes a specific Arduino sketch. Select the firmware for the task before wiring the rig. Pin assignments and serial commands vary between sketches.

| Component | Interface in the source | Function |
| --- | --- | --- |
| [Trial trigger](free_wheel_task/trigger_control/trigger_control.ino) | Command byte `124`, digital pin 7 | Marks a free-wheel trial and returns `SS`, `TS` and `EN` markers over serial. |
| [Wheel motor](forced_wheel_task/motor_control_4tasks/motor_control_4tasks.ino) | Motor outputs 6 and 7, trial output 9, PWM marker 11 | ASCII commands `1`–`4` select forward, backward, fast and slow. The corresponding PWM values are 191, 96, 255 and 127. Calibrate wheel speed under load. |
| [Motion sensor, pump and lick input](free_wheel_task/trigger_pump_and_motion_sensor_control_with_checksum/trigger_pump_and_motion_sensor_control_with_checksum.ino) | ADNS3080 over SPI, chip select 10, lick input 32, active pump output 36 | Accumulates signed displacement and counts rising edges on the lick input. The pump command controls a loop count, so calibrate delivered volume on the actual rig. |
| [Resistive brake](freewheel_break_task/ems_driver_v1/ems_driver_v1.ino) | PWM enable 5, driver inputs 7 and 8, current input A2, trial output 12 | Sets resistance and reports a running average of the current sensor reading. The Python task converts readings to mA using a rig-specific calibration table. |
| [External acquisition](run_forcedwheel_4tasks.py) | `nidaq.PythonServerClient.PythonServer` | Passes the session path to an external recorder, requests start and stop, and reads back recording status. This interface requires a separate server. |

The [mechanical designs](documentations/) include STL files for the camera holder, motor plate, bearing holder, headbar and headbar mounts.

### Motion and lick data over USB

The [checksum firmware](free_wheel_task/trigger_pump_and_motion_sensor_control_with_checksum/trigger_pump_and_motion_sensor_control_with_checksum.ino) sends an 11-byte message. A start marker (`<`) precedes an eight-byte payload, followed by a one-byte checksum and an end marker (`>`). Python checks the sum of the payload bytes modulo 256, decodes the payload with `struct.unpack('<IhH', ...)` and appends host elapsed time.

| Column in the motion task's `*_lickdata.npy` | Meaning | Units |
| --- | --- | --- |
| 0 | Arduino time since the timer reset | ms |
| 1 | Signed sum of sensor `dy` since the preceding firmware report | sensor counts |
| 2 | Cumulative lick count | rising edges |
| 3 | Elapsed time on the acquisition computer | s |

The firmware sends a report every 100 calls to its motion-reading routine and clears the motion accumulator after each report. To count licks per interval, difference the cumulative lick column and account for resets or counter rollover. Check timestamp gaps before treating the rows as evenly sampled.

### Before running a task

- Set `mouse_ID`, `session_ID`, `pre_trial_wait`, `trial_number`, `trial_interval`, camera IDs, `serial_port` and `logfolder_path` in the selected launcher. Create the base log directory and keep its trailing slash. The example port is `/dev/ttyACM0`.
- **Bench-test with actuators disconnected.** Setting `testRun = 1` shortens the session and can reuse an existing test folder. It still opens devices and sends hardware commands.
- **Check the combined sensor sketch before upload.** It assigns pin 9 to both sensor reset and the trial trigger. Resolve the conflict in the firmware and wiring. The trailing `motorON()` function also references an undeclared `top_speed`. Verify the sketch compiles for a board with the required pins and the ADNS3080 library.
- **Check the four-condition launcher before use.** [motor_script.py](forced_wheel_task/motor_script.py) uses an unqualified `auxiliary_functions` import. The launcher passes `trial_interval`, `random` and `novel_task_binary` to `run_motor()`, but those parameters belong to `run_motor_old()`. Reconcile the import, function signature and firmware protocol before starting the external recorder.

## Session data and timing

[The storage helper](forced_wheel_task/auxiliary_functions.py) creates a folder for each mouse, date and session. For example, a session might be stored under `~/Log/mouse_01/12_20_2026/01/`. Non-test runs add a numeric suffix if the session folder already exists.

| File pattern | Contents |
| --- | --- |
| `*_cam1.mkv` | Paired side views |
| `*_cam1_cam2.mkv` | Separate front view when the launcher appends `_cam2` to the primary filename |
| `video_log_cam_*.npy` | Session markers, preview timestamps and elapsed grab times for the paired recorder |
| `*_session_log.npy` | Trial events and task-specific measurements |
| `*_licktimestamp.npy` | Host time reference for the serial reader |
| `*_lickdata.npy` | Lick records, with motion and device time in the sensor variant |
| `*_current_sensor_data.npy` | Brake current estimates and elapsed times stored as unsigned integers |

### Check the achieved acquisition rate

Run this example from a session directory containing a **trusted** paired-camera log. The [recorder](forced_wheel_task/camera_record.py) stores an object array, so loading it requires pickle support.

```python
from pathlib import Path
import numpy as np

logs = list(Path(".").glob("video_log_cam_*.npy"))
if len(logs) != 1:
    raise ValueError(f"Select one paired-camera log from {logs}")

events, elapsed = np.load(logs[0], allow_pickle=True)
t = np.asarray(elapsed, dtype=float).ravel()
dt = np.diff(t)
if not dt.size or not np.all(np.isfinite(dt) & (dt > 0)):
    raise ValueError("Check the log for missing or non-increasing timestamps")

print(f"Mean grab rate     {1 / dt.mean():.1f} Hz")
print(f"Median interval    {1000 * np.median(dt):.2f} ms")
print(f"99th percentile    {1000 * np.percentile(dt, 99):.2f} ms")
```

The recorder logs each grab attempt before checking whether both images were retrieved. A timing entry can therefore exist without a corresponding saved frame. Compare the number of entries with the decoded video frame count before aligning trial events to individual frames.

## Quantifying forepaw movements

The online optical-flow signal describes wheel movement. To study individual paws, first track the left and right paw positions in the recorded videos. The following examples illustrate downstream analyses of those trajectories.

| Measurement | How to calculate it | What it describes |
| --- | --- | --- |
| Excursion | Subtract the minimum paw position from the maximum along a chosen axis within each cycle. | Range of movement along that axis |
| Cycle duration | Measure the interval between successive occurrences of the same event for one paw. | Time taken to complete one cycle |
| Cycle frequency | Take the reciprocal of cycle duration in seconds. | Cycles per second (Hz) |
| Timing variability | Divide the standard deviation of cycle durations by their mean within a movement bout. | Consistency of the rhythm |
| Relative phase | Express the delay between corresponding left and right paw events as a fraction of the reference cycle. | Timing between the two paws, adjusted for cycle duration |

### Worked example — comparing coordination at different speeds

Choose a repeatable event, such as the most forward position of a paw during each cycle. Define a left paw cycle as the interval between consecutive left paw events. For cycles with one matching right paw event, calculate its phase within that interval.

$$
\phi = 360^\circ \frac{t_R - t_L}{t_{L,\mathrm{next}} - t_L}
$$

Here, $t_L$ and $t_{L,\mathrm{next}}$ mark the start and end of the left paw cycle, and $t_R$ is the time of the right paw event within it.

| Example cycle | Cycle duration | Right paw delay | Relative phase |
| --- | ---: | ---: | ---: |
| A | 200 ms | 100 ms | 180° |
| B | 160 ms | 80 ms | 180° |
| C | 160 ms | 40 ms | 90° |

In cycles A and B, the right paw reaches its most forward position halfway through the left paw cycle, even though the delay differs by 20 ms. Cycles B and C have the same duration, but in C the right paw reaches that position a quarter of the way through the cycle. These values are illustrative.

## Author

[Monzilur Rahman](https://github.com/monzilur)

## Licence

Released under the [GNU General Public License v2.0](LICENSE).
