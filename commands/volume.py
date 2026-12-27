def _endpoint():
    from pycaw.pycaw import AudioUtilities

    return AudioUtilities.GetSpeakers().EndpointVolume


def get_volume() -> str:
    """Report the current speaker volume."""
    level = round(_endpoint().GetMasterVolumeLevelScalar() * 100)
    return f"Volume is {level} percent."


def set_volume(percent: int) -> str:
    """Set the speaker volume, from 0 to 100."""
    percent = max(0, min(100, int(percent)))
    _endpoint().SetMasterVolumeLevelScalar(percent / 100, None)
    return f"Volume set to {percent} percent."


def change_volume(delta: int) -> str:
    """Raise (positive) or lower (negative) the volume by some percent."""
    current = round(_endpoint().GetMasterVolumeLevelScalar() * 100)
    return set_volume(current + int(delta))


def set_mute(muted: bool) -> str:
    """Mute or unmute the speakers."""
    _endpoint().SetMute(int(bool(muted)), None)
    return "Muted." if muted else "Unmuted."
