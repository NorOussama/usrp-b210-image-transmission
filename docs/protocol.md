# How the image crosses the link

The SVG is an XML file containing a circle. The modem carries the original 207 bytes, including the XML declaration and line endings. Rendering the drawing is the last step in viewing the result.

## Two packet formats

| Field | Software simulation | RF v2 and Direct |
|---|---|---|
| Payloads per copy of the SVG | 5 × 64 bytes | 6 × 64 bytes |
| Metadata | 64-byte header in the first packet | 44-byte body at index 0 |
| Image capacity per data packet | 64 bytes | 44 bytes |
| Final padding | 49 zero bytes | 13 zero bytes |
| Reassembly | Complete sequence in order | Collect distinct indices across repetitions |

The simulation header contains the eight bytes `B210IMG1`, an unsigned 64-bit size in network byte order, a 32-byte SHA-256 digest and a 16-byte extension field. The [offline verification script](../tools/verify_simulation.py) checks this format against the saved captures.

## RF v2 packet layout

Every 64-byte payload begins with a 20-byte header. Multibyte integers use network byte order.

| Byte offsets | Field | Value for the example |
|---|---|---|
| 0–3 | Protocol signature | `B2I2` |
| 4–11 | First eight bytes of the SHA-256 digest | `6a28c8b677e37aaa` |
| 12–13 | Packet index | 0 through 5 |
| 14–15 | Number of distinct packets | 6 |
| 16–19 | Original length in bytes | 207 |
| 20–63 | Body | Metadata or file fragment |

Index 0 carries the full SHA-256 digest and a 12-byte extension field. Indices 1–4 each carry 44 bytes. Index 5 carries the remaining 31 bytes followed by 13 zero bytes. The receiver checks and removes the padding using the original length.

The transmitter whitens each payload with a fixed, public XOR mask to break up repeated bit patterns. The modem then adds CRC32. On reception, only payloads that pass CRC32 reach the reassembler. The mask is reversible and provides no confidentiality.

## Recovering a missed fragment

In this illustrative sequence, the receiver collects indices `0, 1, 3, 4` first, followed by `1, 2, 4, 5`. The second pass supplies both missing fragments. Indices 1 and 4 each count once toward completion. Eight arrivals give six distinct positions.

The receiver groups packet bodies by index and chooses the most frequently observed content if copies disagree. It checks the extension, digest and padding before accepting the image. With the Direct graph, only one verified image is emitted. Closing the window triggers a second comparison against the original file on the same host.

The transmitter repeats the entire sequence. The receiver sends no acknowledgements or requests for individual packets.

## Modem and timing

The BPSK modem applies differential encoding and pulse shaping. The receiver uses a root-raised-cosine matched filter, gain control, symbol synchronization, a Costas loop, constellation decoding and differential decoding. Access-code detection and bit repacking precede CRC verification.

The image graphs use 200,000 samples/s and four samples per symbol. With one bit per BPSK symbol, the nominal raw rate is 50 kbit/s. Each frame contains 250 preamble bytes, 12 modem header bytes, 64 payload bytes, four CRC bytes and eight postamble bytes. At 338 bytes per frame, one ideal six-frame cycle takes 324.48 ms. The 207-byte image accounts for about 10.21% of the transmitted bytes in that cycle.

These figures describe the frame format. Startup, acquisition and repeated transmissions affect how long a real transfer takes. See [the report](report-fr.pdf), pages 18–24, for the calculations and the limits of the measurements.
