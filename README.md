# Forepaw Treadmill

**A versatile behavioral platform for studying voluntary and motor-driven locomotion in head-fixed mice.**

The forepaw treadmill is designed to facilitate sustained and smooth forelimb locomotion in head-fixed mice while enabling simultaneous neural recordings. The system supports both voluntary (free) and externally controlled (driven) locomotion, allowing direct comparisons between self-initiated and externally imposed movements.

## Motivation

Flat and cylindrical treadmills are widely used to investigate the neural mechanisms underlying movement and locomotion in mice [1–3]. However, conventional four-paw treadmills present several challenges under head-fixed conditions.

We observed that mice frequently gripped the treadmill surface, exhibited pronounced spinal curvature, and resisted prolonged motor-driven locomotion, consistent with previous observations [3]. During voluntary locomotion, mice also tended to exhibit relatively short running bouts.

To address these limitations, we developed a forepaw treadmill that incorporates a stationary platform supporting the hindlimbs while allowing the forelimbs to move freely on a rotating cylinder. This configuration provides a stable postural base and facilitates smoother, more sustained locomotion.

## Key Features

- Voluntary and motor-driven locomotion
- Stationary hindlimb support for postural stability
- Lightweight, low-inertia treadmill for voluntary movement
- Arduino-based motor control
- High-speed optical tracking of treadmill movement
- Hardware synchronization with neural recording systems
- Compatibility with fiber photometry and other head-fixed recording techniques

## Hardware Design

The system consists of a cylindrical Styrofoam treadmill, a stationary hindlimb platform, and a custom-designed headbar and headbar holder. The hindlimb platform is positioned at the same height as the uppermost surface of the treadmill.

Two configurations were developed to accommodate different experimental paradigms.

### Motor-Driven Treadmill

The motor-driven configuration enables precise external control of locomotion.

| Component | Specification |
|---|---|
| Treadmill | Styrofoam cylinder |
| Surface | Protective PVC covering |
| Motor | 12 V DC motor |
| Motor driver | L298N |
| Controller | Arduino microcontroller |
| Hindlimb support | Stationary platform |
| Head fixation | Custom headbar and holder |

The PVC covering protects the Styrofoam cylinder from scratching and mechanical damage during repeated use. The Arduino microcontroller controls the motor through an L298N motor driver, enabling programmable locomotion and rest intervals.

### Free Treadmill

The free treadmill allows mice to initiate, regulate, and terminate locomotion voluntarily.

The treadmill uses a lightweight Styrofoam cylinder without a PVC covering to minimize rotational inertia and reduce the effort required to initiate movement.

A high-speed motion camera positioned alongside the cylinder tracks treadmill rotation, enabling the reconstruction of running speed and the identification of locomotor bouts.

## Behavioral Paradigms

### Motor-Driven Locomotion

Each recording session consists of ten alternating periods of motor-driven locomotion and rest.

| Parameter | Value |
|---|---|
| Session duration | 30 min |
| Number of trials | 10 |
| Running duration | 90 s |
| Inter-trial interval | 90 s |
| Total running duration | 15 min |
| Total rest duration | 15 min |

Each trial consists of 90 seconds of motor-driven running followed by a 90-second inter-trial interval.

### Voluntary Locomotion

Mice are allowed to run freely throughout a 30-minute recording session.

Treadmill speed is recorded continuously, and locomotor bouts are identified post hoc by applying a speed threshold to distinguish running from stationary periods.

This paradigm enables the investigation of spontaneous movement initiation, maintenance, and termination.

## Integration with Neural Recordings

### Dopamine Fiber Photometry

We used the forepaw treadmill to investigate dopamine dynamics in the dorsolateral striatum (DLS) during voluntary and motor-driven locomotion in head-fixed mice.

Dopamine dynamics were recorded using the genetically encoded fluorescent dopamine indicator GRAB-DA3m [4].

### Hardware Synchronization

An Arduino-generated square-wave pulse was transmitted to the fiber photometry acquisition system to synchronize behavioral and fluorescence recordings.

This enables temporal alignment of dopamine signals with locomotor events, including movement onset, sustained running, and movement cessation.

## Applications

The forepaw treadmill provides a behavioral platform for investigating:

- Neural mechanisms of voluntary and externally driven movement
- Dopaminergic regulation of locomotion
- Movement initiation and termination
- Motor learning and adaptation
- Forelimb motor control
- Neural correlates of movement speed and duration
- Motor dysfunction in animal models of neurological disorders

## References

1. Cichon, J. & Gan, W.-B. (2015). Branch-specific dendritic Ca²⁺ spikes cause persistent synaptic plasticity. *Nature*, 520, 180–185. [DOI](https://doi.org/10.1038/nature14251)

2. Howe, M. W. & Dombeck, D. A. (2016). Rapid signalling in distinct dopaminergic axons during locomotion and reward. *Nature*, 535, 505–510. [DOI](https://doi.org/10.1038/nature18942)

3. Carlsen, J. et al. (2022). Versatile treadmill system for measuring locomotion and neural activity in head-fixed mice. *STAR Protocols*, 3, 101701. [DOI](https://doi.org/10.1016/j.xpro.2022.101701)

4. Zhuo, Y. et al. (2024). Improved green and red GRAB sensors for monitoring dopaminergic activity in vivo. *Nature Methods*. [DOI](https://doi.org/10.1038/s41592-023-02100-w)

## Author

**Monzilur Rahman**  
Cornell University

## License

This project is distributed under the GNU General Public License v2.0.
See [LICENSE](LICENSE) for details.
