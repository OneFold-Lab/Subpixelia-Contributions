# Scale, round: from 960x540 to 1920x1080

`scale-round.net8`, 375 kB, SHA-256 in [`scale-round.net8.sha256`](scale-round.net8.sha256). Added on 2026-12-20 as `trained/scale/scale.net8`.

Replaced on 2026-12-21 by the [elliptical network](../scale/README.md), which is better in 18 of 19 test recordings. This one stays for versions of Subpixelia before pull request #116, which cannot read the elliptical one.

It is for the [learned upscaler](https://github.com/OneFold-Lab/Subpixelia/blob/main/backends/learned/README.md) of Subpixelia, in the version with the pass for mirrors (pull request #104) or later. The host passes the content of the file in `UcNetworkInfo`. 11 layers, 32 channels, 8 bits.

## Origin

Trained by this project on one Radeon RX 6800, in three runs that build on each other: 50 minutes, 45 minutes, and 45 minutes with the pass for mirrors. The output of other upscalers was not used as a teacher.

| Training data | Licence |
| ------------- | ------- |
| Amazon Lumberyard Bistro, through the [project for Godot](https://github.com/Jamsers/Bistro-Demo-Tweaked), with our own camera paths and light | Graphics CC BY 4.0, code MIT |
| Random rooms, made by our own scripts | Our own, Apache-2.0 |

Licence of the network: Apache-2.0. Please keep this credit with it: *Amazon Lumberyard, "Amazon Lumberyard Bistro", Open Research Content Archive (ORCA), 2017, <https://developer.nvidia.com/orca/amazon-lumberyard-bistro>, CC BY 4.0. Rendered with changes.*

## Measurements

17 recordings that were not used for training, compared with FSR 3.1 ([all values and method](https://github.com/OneFold-Lab/Subpixelia/blob/main/docs/research/training-plan.md#mirrors-and-scale)):

- The image is nearer to the reference in all 17, by 0.2 to 2.2 dB.
- Its change from frame to frame is nearer in 16. On the deck at sea it is 0.2 dB worse, so it flickers a little more there.
- The rule for mirrors was tuned with seven of these recordings.
- GPU time on the RX 6800: about 1.1 ms.

Storing the network with 8 bits costs less than 0.04 dB.

## Not tested

- Any GPU other than the Radeon RX 6800, and Windows
- Games
- Other sizes than twice the width and height

Known limits: water without motion vectors flickers, and soft pictures in mirrors are not recognised.
