"""Is this file really audio? Answered from its bytes, never from its name or what a server claimed."""
import ffmpeg

EXTENSIONS = (".wav", ".mp3", ".ogg", ".oga", ".opus", ".flac", ".aif", ".aiff", ".m4a", ".aac", ".weba")
MIME = {".wav": "audio/wav", ".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".oga": "audio/ogg",
        ".opus": "audio/ogg", ".flac": "audio/flac", ".aif": "audio/aiff", ".aiff": "audio/aiff",
        ".m4a": "audio/mp4", ".aac": "audio/aac", ".weba": "audio/webm"}
_RATES = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}
_KBPS_V1 = {3: (32, 64, 96, 128, 160, 192, 224, 256, 288, 320, 352, 384, 416, 448),
            2: (32, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 384),
            1: (32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320)}
_KBPS_V2 = {3: (32, 48, 56, 64, 80, 96, 112, 128, 144, 160, 176, 192, 224, 256),
            2: (8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160),
            1: (8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)}


def _mpeg_length(data, at):
    """Length of the MPEG audio frame starting at `at`, or 0 when there is none."""
    head = data[at:at + 4]
    if len(head) < 4 or head[0] != 0xFF or head[1] & 0xE0 != 0xE0:
        return 0
    version, layer = head[1] >> 3 & 3, head[1] >> 1 & 3
    kbps, rate, padding = head[2] >> 4, head[2] >> 2 & 3, head[2] >> 1 & 1
    if version == 1 or layer == 0 or kbps in (0, 15) or rate == 3:
        return 0
    bits = (_KBPS_V1 if version == 3 else _KBPS_V2)[layer][kbps - 1] * 1000
    hertz = _RATES[version][rate]
    if layer == 3:
        return (12 * bits // hertz + padding) * 4
    return (72 if layer == 1 and version != 3 else 144) * bits // hertz + padding


def _adts_length(data, at):
    head = data[at:at + 6]
    if len(head) < 6 or head[0] != 0xFF or head[1] & 0xF6 != 0xF0 or head[2] >> 2 & 15 > 12:
        return 0
    length = (head[3] & 3) << 11 | head[4] << 3 | head[5] >> 5
    return length if length > 7 else 0


def _frames(data, at, length_of):
    """A frame at `at` followed by another one, or by the end of what was read."""
    length = length_of(data, at)
    return bool(length) and (at + length + 6 > len(data) or bool(length_of(data, at + length)))


def _magic(path):
    with open(path, "rb") as file:
        head = file.read(16384)
        tagged = head[:3] == b"ID3" and len(head) > 10
        if tagged:
            size = 0
            for byte in head[6:10]:
                size = size << 7 | byte & 0x7F
            file.seek(10 + size + (10 if head[5] & 0x10 else 0))
            head = file.read(16384)
    if head[:4] in (b"RIFF", b"RF64") and head[8:12] == b"WAVE":
        return ".wav"
    if head[:4] == b"fLaC":
        return ".flac"
    if head[:4] == b"OggS":
        start = head[:128]
        if b"OpusHead" in start:
            return ".opus"
        return ".ogg" if b"\x01vorbis" in start or b"\x7fFLAC" in start or b"Speex" in start else None
    if head[:4] == b"FORM" and head[8:12] in (b"AIFF", b"AIFC"):
        return ".aiff"
    if head[4:8] == b"ftyp":
        return ".m4a" if head[8:12] in (b"M4A ", b"M4B ", b"mp42", b"isom", b"iso2", b"dash") else None
    if _frames(head, 0, _adts_length):
        return ".aac"
    # Some MP3 files pad the space after their tag with zero bytes.
    at = len(head) - len(head.lstrip(b"\0")) if tagged else 0
    return ".mp3" if _frames(head, at, _mpeg_length) else None


def sniff(path, ffprobe=None):
    """The extension that fits the content, or None when it is not audio. ffprobe, if given, must agree."""
    extension = _magic(path)
    if extension is None:
        return None
    if ffprobe is None:
        # Without ffprobe an MP4 cannot be told from a video, so only the audio brands pass.
        if extension == ".m4a":
            with open(path, "rb") as file:
                return extension if file.read(12)[8:12] in (b"M4A ", b"M4B ") else None
        return extension
    streams = (ffmpeg.probe(ffprobe, path) or {}).get("streams", [])
    has_audio = any(stream.get("codec_type") == "audio" for stream in streams)
    has_video = any(stream.get("codec_type") == "video"
                    and not (stream.get("disposition") or {}).get("attached_pic") for stream in streams)
    return extension if has_audio and not has_video else None
