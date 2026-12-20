# Forepaw Treadmill

**Quantifying forelimb movement and bilateral coordination in mice**

![Behavioural neuroscience](https://img.shields.io/badge/Research-Behavioural%20Neuroscience-51459D)
![Motor control](https://img.shields.io/badge/Focus-Motor%20Control-006D77)
![Kinematics](https://img.shields.io/badge/Analysis-Kinematics-285B91)

## Overview

How consistently does a mouse repeat a forepaw movement, and how precisely does it coordinate the two paws?

The forepaw treadmill task provides a way to study these questions across successive movement cycles. Two mice can maintain the same average movement frequency while differing in the paths their paws follow, the regularity of their movements or the timing of one paw relative to the other.

The project focuses on three aspects of motor behaviour.

- **Trajectory** — What path does each forepaw follow during a movement cycle?
- **Rhythm** — How much does the duration of a cycle vary from one repetition to the next?
- **Coordination** — Does the timing between the left and right forepaws change as movement frequency changes?

## Getting started

Clone the repository using SSH.

```bash
git clone git@github.com:monzilur/forepaw_treadmill.git
cd forepaw_treadmill
```

Alternatively, [download the source as a ZIP archive](https://github.com/monzilur/forepaw_treadmill/archive/refs/heads/main.zip).

## Quantifying forepaw movements

The following examples illustrate how to interpret bilateral paw trajectories. Each measurement addresses a different aspect of the movement.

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
