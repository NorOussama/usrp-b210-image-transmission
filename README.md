# BPSK image transmission with GNU Radio and a USRP B210

We sent a 207-byte SVG over a 2.45 GHz radio link using one USRP B210 and two antennas. The transmitter reads the SVG as bytes. The receiver collects numbered fragments across repeated transmissions and writes the reconstructed image to disk.

[French lab report with five flowgraph diagrams](docs/report-fr.pdf) · [Final flowgraph](flowgraphs/05-direct/B210_Image_Direct.grc) · [Simulation results](results/simulation/verification.json)

## Why we changed the receiver

Our first radio test delivered **71 packets that passed CRC32**, yet the receiver could not reconstruct a single complete image. It expected five consecutive packets in the correct order. The log showed how many packets arrived, but gave us no way to identify the missing fragments.

In the second version, each packet carries a file identifier and an index. The receiver can keep useful fragments from one pass and fill the gaps on the next. Here is an example from the [packet walkthrough](docs/protocol.md) using the six indices of our test image.

| Reception | 0 · metadata | 1 | 2 | 3 | 4 | 5 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| First pass | ✓ | ✓ | — | ✓ | ✓ | — |
| Second pass | — | ✓ | ✓ | — | ✓ | ✓ |
| Combined | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

The final flowgraph implements this protocol in two embedded Python blocks, **Image Packetizer** and **Image Reassembler**. GNU Radio reads the original file and writes the received SVG directly. The intermediate payload files used during debugging are no longer needed.

## Try it without a radio

From the repository root, run the following command with Python 3.9 or later.

```bash
python tools/verify_simulation.py
```

The script checks the saved transmit and receive payloads, the image header, padding, SHA-256 digest, reconstructed SVG and JSON log. It needs only the Python standard library. A successful check prints the following result.

```text
PASS: 5 matching payloads, 207 identical SVG bytes, 49 zero padding bytes.
SHA-256: 6a28c8b677e37aaa88984cd72336ca752156ebf95fddf9bae4b2dd17903e8bde
```

To run the modem itself, open [B210_Image.grc](flowgraphs/02-simulation/B210_Image.grc) in GNU Radio Companion, keep the bundled SVG beside it and click **Run**. Allow about 15 seconds, then close the plot window with **X** to trigger verification. Check `transfer_output/verification.json` in the same directory. New runs leave the [archived results](results/simulation/) intact.

## Lab sequence

| Stage | What to open | What to check |
|---|---|---|
| 1 · BPSK modem | [Text transfer](flowgraphs/01-bpsk/Bpsk_file_transfer5.grc) | Compare a generated text file with its decoded copy. |
| 2 · Image simulation | [Software channel](flowgraphs/02-simulation/B210_Image.grc) | Recover the SVG from five payloads and compare every byte. |
| 3 · RF tone | [B210 tone test](flowgraphs/03-tone/B210_RF_Test.grc) | Move the spectral peak from +100 to +200 kHz. |
| 4 · Indexed packets | [RF v2](flowgraphs/04-rf/B210_Image_RF.grc) | Inspect received payloads and count distinct fragments. |
| 5 · Direct image transfer | [File Source to File Sink](flowgraphs/05-direct/B210_Image_Direct.grc) | Reassemble six indexed payloads and save one verified image. |

The [lab guide](docs/lab-guide.md) covers setup, receiver checks, plot interpretation and output locations. The three RF graphs require a B210 and a configured device serial before use.

## What we verified

| Test | Evidence |
|---|---|
| Software channel | [Sent](flowgraphs/02-simulation/Circle_-_black_simple.svg) and [received](results/simulation/received_image.svg) SVGs match byte for byte. Both payload captures contain 320 bytes. |
| RF tone | The captured peak moved with the test tone. Compare [100 kHz](docs/figures/tone-100khz.png) and [200 kHz](docs/figures/tone-200khz.png). |
| RF v2 | The recovered SVG opened in a browser. Page 19 of the report shows the file and the rendered circle. |
| Direct transfer | The team reported successful operation. The final RF verification logs were not retained. |

The test bench used one computer, one B210 and two antennas. The computer knew the source file at both ends. The archived byte comparison covers the software test. We did not measure range, bit error rate or sustained throughput.

## Project team

**Oussama Nor · Abderrahmane Semmane · Souhail Matrache · Souheib Hassan Ahmed**

ENSA Tétouan, GSTR3 · Ingénierie Spatiale · 2026–2027  
Supervised by Prof. Naoufal Raissouni

The modem builds on Frank Fu’s GNU Radio tutorial [File transfer using Packet and BPSK](https://wiki.gnuradio.org/index.php?title=File_transfer_using_Packet_and_BPSK). Our work covers the image protocol, B210 integration, packet reassembly and file verification. The [generated simulation script](flowgraphs/02-simulation/b210_image_transfer_v2.py) retains its original GPL-3.0 notice. The [corresponding license text](LICENSES/GPL-3.0.txt) is included.
