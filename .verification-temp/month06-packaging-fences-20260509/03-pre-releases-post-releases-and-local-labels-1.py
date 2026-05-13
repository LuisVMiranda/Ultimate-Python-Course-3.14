from dataclasses import dataclass
import re


CHANNEL_PATTERN = re.compile(
    r"^(?P<release>[0-9]+(?:\.[0-9]+)*)"
    r"(?:(?P<pre>a|b|rc)(?P<pre_number>[0-9]+))?"
    r"(?:(?P<post>\.post[0-9]+))?"
    r"(?:(?P<dev>\.dev[0-9]+))?"
    r"(?:(?P<local>\+[a-z0-9]+(?:[._-][a-z0-9]+)*))?$"
)


@dataclass(frozen=True)
class ChannelReview:
    version: str
    channel: str
    public_release_candidate: bool
    notes: tuple[str, ...]


def classify_release_channel(version: str) -> ChannelReview:
    match = CHANNEL_PATTERN.fullmatch(version)
    if not match:
        return ChannelReview(version, "invalid", False, ("Use a standard version label.",))

    notes: list[str] = []
    channel = "final"
    public_release_candidate = True

    if match.group("pre"):
        channel = "pre-release"
        public_release_candidate = False
        notes.append("Use for testing before the final release.")

    if match.group("post"):
        channel = "post-release"
        notes.append("Use for a correction after a final release.")

    if match.group("dev"):
        channel = "development"
        public_release_candidate = False
        notes.append("Use for work-in-progress builds, not normal public release.")

    if match.group("local"):
        notes.append("Local labels are advanced and should be intentional.")

    return ChannelReview(version, channel, public_release_candidate, tuple(notes))


if __name__ == "__main__":
    for version in ["0.6.0", "0.7.0rc1", "0.6.0.post1", "0.8.0.dev2", "0.6.0+local.1"]:
        print(classify_release_channel(version))