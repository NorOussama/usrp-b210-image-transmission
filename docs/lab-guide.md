# Running the lab

The original setup used Windows, Radioconda, GNU Radio 3.10.12.0, UHD 4.8.0.0 and the Qt GUI. The [French report](report-fr.pdf) includes device discovery and firmware troubleshooting on pages 4–5. Pages 26–30 contain the five full flowgraphs.

## Software tests

1. In a GNU Radio environment, run `gnuradio-config-info --version` and launch `gnuradio-companion`.
2. Open the [baseline modem](../flowgraphs/01-bpsk/Bpsk_file_transfer5.grc). It generates ten groups of 64 identical digits. Run it and compare `bpsk_transmit.txt` with `bpsk_receive.txt` after closing the window. See the [text test plot](figures/bpsk-text.png).
3. Open the [image simulation](../flowgraphs/02-simulation/B210_Image.grc). The supplied SVG must be in the same directory as the generated Python script. Allow about 15 seconds, close the plot normally with **X**, then read `transfer_output/verification.json`. Look for `status` equal to `success` and `matches_original_byte_for_byte` equal to `true`.

![GNU Radio simulation showing channel I/Q samples and recovered symbols](figures/bpsk-simulation.png)

The saved traces show the modem in operation. The verification log and received bytes establish the result. The [archived run](../results/simulation/) is kept separately so that a new run cannot overwrite the evidence.

## Configure the USRP B210

The remaining graphs transmit RF signals. Use an authorized lab setup and confirm the frequency and gain settings with the lab supervisor before starting.

1. Connect the B210 over USB 3. Run `uhd_find_devices` and `uhd_usrp_probe` from the environment used by GNU Radio. The [receive-only capture](figures/rx-100mhz.png) shows the preliminary 100 MHz check. This step is documented as a screenshot on page 5 of the report.
2. The team used two VERT2450 antennas on RF A, one on **TX/RX** and the other on **RX2**. Both UHD blocks use the same radio, subdevice `A:A` and channel 0.
3. In each RF graph, replace `YOUR_SERIAL` in **Device Address** in both the USRP Sink and USRP Source with the serial from UHD. Keep the `serial=` prefix. The report uses B210-A and B210-B as labels for the two boards used at different stages. The published flowgraphs use a placeholder so you can select your own board.

| Setting in the original lab | Tone test | RF image transfer |
|---|---:|---:|
| Center frequency | 2.45 GHz | 2.45 GHz |
| Sample rate | 1 MS/s | 200 kS/s |
| TX gain | 20 dB | 40 dB |
| RX gain | 30 dB | 40 dB |
| Digital amplitude scale | 0.1 | 0.2 |

The gain settings describe the device configuration. The team did not measure absolute radiated power.

## Run the RF tests

**Tone test.** In [B210_RF_Test.grc](../flowgraphs/03-tone/B210_RF_Test.grc), compare the peak at `tone_freq = 100e3` with the peak at `200e3`. The peak should move by 100 kHz. The report refers to the original filename with a `(2)` suffix.

| +100 kHz offset | +200 kHz offset |
|---|---|
| ![First tone capture](figures/tone-100khz.png) | ![Second tone capture](figures/tone-200khz.png) |

**RF v2.** Run [B210_Image_RF.grc](../flowgraphs/04-rf/B210_Image_RF.grc) with the bundled SVG. The graph repeats its six numbered packets. Allow about 20 seconds for the sample image, close the GUI with **X** and inspect `rf_transfer_output/`. It contains the transmitted and received payloads, the verification log and, on success, the reconstructed file.

**Direct transfer.** Open [B210_Image_Direct.grc](../flowgraphs/05-direct/B210_Image_Direct.grc). The `image_file` variable selects the original SVG. Keep **File Source → Repeat** enabled. Run the test, close the window normally and wait for the final console message. Check `image_transfer_output/verification.json` and `image_transfer_output/received_image.svg`. The Direct graph writes no intermediate payload files.

## Reading the result

For the bundled SVG, a complete RF transfer has six distinct indices, an empty `missing_packet_indices` list, 207 image bytes and `matches_original_byte_for_byte` set to `true`. A high packet count can include many copies of the same fragment. If an index is missing, inspect the tone test and receiver traces before repeating the run.

Each run refreshes the files in its own output directory. Keep any logs you need outside those directories. The time windows above are observation periods. Only the final verification result establishes whether the transfer completed.
