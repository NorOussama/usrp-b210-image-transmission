"""Check the archived BPSK simulation with Python's standard library."""

import hashlib
import json
from pathlib import Path
import struct
import sys


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "flowgraphs/02-simulation/Circle_-_black_simple.svg"
RESULTS = ROOT / "results/simulation"
HEADER = struct.Struct(">8sQ32s16s")
EXPECTED_SHA256 = "6a28c8b677e37aaa88984cd72336ca752156ebf95fddf9bae4b2dd17903e8bde"


def verify(source=SOURCE, results=RESULTS):
    """Raise ValueError on a missing, corrupt or inconsistent result."""
    image = source.read_bytes()
    tx = (results / "tx_payload.bin").read_bytes()
    rx = (results / "rx_payload.bin").read_bytes()
    received = (results / "received_image.svg").read_bytes()
    report = json.loads((results / "verification.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256(image).digest()
    if len(image) != 207 or digest.hex() != EXPECTED_SHA256:
        raise ValueError("The source differs from the lab's 207-byte SVG.")
    if rx != tx or len(rx) != 320:
        raise ValueError("Expected five matching 64-byte payloads.")
    magic, size, checksum, suffix = HEADER.unpack_from(rx)
    if (magic, size, checksum, suffix) != (b"B210IMG1", len(image), digest, b".svg".ljust(16, b"\0")):
        raise ValueError("Invalid metadata in the first packet.")
    end = HEADER.size + size
    if rx[HEADER.size:end] != image or received != image:
        raise ValueError("Received image bytes differ from the original.")
    if rx[end:] != bytes(49):
        raise ValueError("Expected 49 zero bytes of final padding.")
    expected = {
        "status": "success",
        "image_bytes": size,
        "received_payload_bytes": len(rx),
        "packets": 5,
        "packet_payload_bytes": 64,
        "padding_bytes": 49,
        "sha256": digest.hex(),
        "matches_original_byte_for_byte": True,
    }
    if not isinstance(report, dict) or any(report.get(k) != v for k, v in expected.items()):
        raise ValueError("The verification log disagrees with the archived bytes.")


if __name__ == "__main__":
    try:
        verify()
    except (OSError, ValueError) as error:
        sys.exit(f"FAIL: {error}")
    print("PASS: 5 matching payloads, 207 identical SVG bytes, 49 zero padding bytes.")
    print(f"SHA-256: {EXPECTED_SHA256}")
