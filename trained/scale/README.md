# Scale: from 960x540 to 1920x1080

`scale.net8`, 385 kB, SHA-256 in [`scale.net8.sha256`](scale.net8.sha256). Added on 2026-12-21, trained on with water on the same day. The version before is in the history of this repository (commit 6002ea5).

It is for the [learned upscaler](https://github.com/OneFold-Lab/Subpixelia/blob/main/backends/learned/README.md) of Subpixelia, in the version with the elliptical Gaussian (pull request #116) or later. Older versions refuse the file; for them the [round network](../scale-round/README.md) stays here. The host passes the content of the file in `UcNetworkInfo`. 11 layers, 32 channels, 8 bits, 5 decisions for each output pixel.

## Origin

Trained by this project on one Radeon RX 6800: it starts from the [round network](../scale-round/README.md), whose last layer got two more values for each output pixel, and was trained on for 70 minutes. Then followed 20 minutes with recordings of water added. The two values stretch the Gaussian over the new samples along a direction, after Sony's PSSR 2. The output of other upscalers was not used as a teacher.

| Training data | Licence |
| ------------- | ------- |
| Amazon Lumberyard Bistro, through the [project for Godot](https://github.com/Jamsers/Bistro-Demo-Tweaked), with our own camera paths and light | Graphics CC BY 4.0, code MIT |
| Random rooms, made by our own scripts | Our own, Apache-2.0 |
| Random ponds, brooks and lakes (eight recordings), made by our own scripts | Our own, Apache-2.0 |

Licence of the network: Apache-2.0. Please keep this credit with it: *Amazon Lumberyard, "Amazon Lumberyard Bistro", Open Research Content Archive (ORCA), 2017, <https://developer.nvidia.com/orca/amazon-lumberyard-bistro>, CC BY 4.0. Rendered with changes.*

## Measurements

19 recordings that were not used for training, in the backend with 8 bits ([all values and method](https://github.com/OneFold-Lab/Subpixelia/blob/main/docs/research/compare-fsr41.md)). Mean, higher is better:

| | FSR 3.1 | FSR 4.1 | Before the water | This network |
| --- | --- | --- | --- | --- |
| Image | 33.63 dB | 35.13 dB | 35.23 dB | **35.31 dB** |
| Edges | 20.61 dB | 22.41 dB | **22.60 dB** | 22.57 dB |
| Change from frame to frame | 31.65 dB | 32.88 dB | 32.99 dB | **33.03 dB** |

- **Better on water:** turn in the forest +1.17 dB, deck at sea +0.27 dB, storm at sea +0.19 dB, and +0.41 and +2.65 dB in two more random waters that were not trained with.
- **Worse:** one of the two recordings of the bar, with much glass, loses 0.39 dB, and 0.60 dB at its edges. Without the four recordings of forest and sea, the image stays the same on average and edges lose 0.06 dB.
- **Against FSR 4.1:** nearer to the reference on average, but FSR 4.1 is better in 12 of the 19 recordings, and by 0.08 dB on average in the 8 from scenes unlike our training.
- **Against FSR 3.1:** nearer to the reference in all 19.
- GPU time on the RX 6800: 1.25 ms, as before.
- Storing the network with 8 bits costs 0.009 dB on average (12 recordings), but 0.11 dB in the bar named above.

## Not tested

- Any GPU other than the Radeon RX 6800, and Windows
- Games
- Other sizes than twice the width and height
- By eye, in motion
- A training of the same length without water, so a part of the gain may come from the longer training

Known limits: glass in front of dark, detailed rooms, as in the bar, and soft pictures in mirrors, which are not recognised.
