# Scale: from 960x540 to 1920x1080

`scale.net8`, 385 kB, SHA-256 in [`scale.net8.sha256`](scale.net8.sha256). Added on 2026-12-21.

It is for the [learned upscaler](https://github.com/OneFold-Lab/Subpixelia/blob/main/backends/learned/README.md) of Subpixelia, in the version with the elliptical Gaussian (pull request #116) or later. Older versions refuse the file; for them the [round network](../scale-round/README.md) stays here. The host passes the content of the file in `UcNetworkInfo`. 11 layers, 32 channels, 8 bits, 5 decisions for each output pixel.

## Origin

Trained by this project on one Radeon RX 6800: it starts from the [round network](../scale-round/README.md), whose last layer got two more values for each output pixel, and was trained on for 70 minutes. These values stretch the Gaussian over the new samples along a direction, after Sony's PSSR 2. The output of other upscalers was not used as a teacher.

| Training data | Licence |
| ------------- | ------- |
| Amazon Lumberyard Bistro, through the [project for Godot](https://github.com/Jamsers/Bistro-Demo-Tweaked), with our own camera paths and light | Graphics CC BY 4.0, code MIT |
| Random rooms, made by our own scripts | Our own, Apache-2.0 |

Licence of the network: Apache-2.0. Please keep this credit with it: *Amazon Lumberyard, "Amazon Lumberyard Bistro", Open Research Content Archive (ORCA), 2017, <https://developer.nvidia.com/orca/amazon-lumberyard-bistro>, CC BY 4.0. Rendered with changes.*

## Measurements

19 recordings that were not used for training, compared with the round network, both with 8 bits in the backend ([all values and method](https://github.com/OneFold-Lab/Subpixelia/blob/main/docs/research/where-scale-loses.md#elliptical-gaussian-measured-on-2026-12-21)):

- The image is nearer to the reference by 0.39 dB on average, and its change from frame to frame by 0.38 dB.
- Better in 18 of 19. In the bar it stays the same (−0.01 dB); its worst edges lie behind glass.
- Largest gains: room 921 +1.2 dB, deck at sea +0.8 dB, room 910 +0.7 dB.
- GPU time on the RX 6800: 1.25 ms instead of 1.15 ms.

Storing the network with 8 bits costs 0.012 dB. It was not compared with FSR 3.1 again; the round network was nearer to the reference than FSR 3.1 in all 17 recordings of that comparison.

## Not tested

- Any GPU other than the Radeon RX 6800, and Windows
- Games
- Other sizes than twice the width and height

Known limits: water without motion vectors flickers, and soft pictures in mirrors are not recognised.
