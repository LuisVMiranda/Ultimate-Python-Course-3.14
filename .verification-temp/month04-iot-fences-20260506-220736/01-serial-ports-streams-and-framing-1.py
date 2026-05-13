from dataclasses import dataclass


@dataclass(frozen=True)
class SerialFrame:
    number: int
    payload: str


def split_frames(chunks: list[bytes]) -> list[SerialFrame]:
    buffer = b""
    frames: list[SerialFrame] = []

    for chunk in chunks:
        if not chunk:
            continue
        buffer += chunk
        while b"\n" in buffer:
            raw_line, buffer = buffer.split(b"\n", 1)
            text = raw_line.decode("utf-8", errors="strict").strip()
            if text:
                frames.append(SerialFrame(number=len(frames) + 1, payload=text))

    return frames


demo_chunks = [
    b"TEMP=22.",
    b"4,HUM=44.0,STATUS=OK\nTEMP=22.6",
    b",HUM=43.8,STATUS=OK\n",
]

for frame in split_frames(demo_chunks):
    print(frame)