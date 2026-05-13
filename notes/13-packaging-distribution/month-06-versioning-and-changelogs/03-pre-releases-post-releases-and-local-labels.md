# Pre-Releases Post-Releases And Local Labels

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain final, pre-release, post-release, development, and local version labels.
- Choose conservative version labels for beginner releases.
- Identify when a label communicates testing status rather than final availability.
- Build a small release-channel classifier.

## 🧠 Layman Explanation

Not every package version means "ready for everyone." Some labels mean "try this before the final release," some mean "small correction after the final release," and some mean "private build for a local environment."

> Key mental model: version suffixes tell people and tools what kind of release they are looking at.

Most beginner portfolio packages should use final versions such as `0.6.0`. Special suffixes are useful, but they should not be added just to look advanced.

## 🌍 Why This Matters

Companies often need release candidates for testing, post releases for documentation or packaging corrections, and development releases for internal workflows. Misusing those labels creates confusion. For example, publishing `1.0.0rc1` as if it were final may cause users to install a test release by mistake.

Local version labels can identify downstream or environment-specific builds, but public beginner releases should usually avoid them unless a packaging expert has chosen that workflow.

## 📚 Concept Walkthrough

| Label Shape | Plain Meaning | Beginner Guidance |
|---|---|---|
| `1.2.0` | Final release | Default choice for normal releases |
| `1.2.0a1` | Alpha pre-release | Early testing, unstable expectations |
| `1.2.0b1` | Beta pre-release | Broader testing before final |
| `1.2.0rc1` | Release candidate | Almost-final testing |
| `1.2.0.post1` | Post release | Correction after a final release |
| `1.2.0.dev1` | Development release | Work-in-progress signal |
| `1.2.0+local.1` | Local label | Environment-specific build signal |

## 💻 Code Example

This example classifies common version labels. It accepts local labels for review, but it warns that beginner public releases should avoid them unless the workflow is intentional.

```python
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
```

This classifier teaches vocabulary and release intent. It is not a full dependency resolver, and it does not decide what installers should choose.

## ⚠️ Common Mistakes

- Using a release candidate label for a normal final release.
- Creating a post release for new features instead of corrections.
- Publishing development labels without explaining that they are work in progress.
- Assuming local labels are a beginner-friendly way to show build numbers.
- Sorting versions as plain strings instead of using packaging-aware tools.

## 💡 Reminder

If the release is normal, use a normal final version. Special labels should carry special meaning.

## 🧼 Clean-Code Lens

- Separate classification from printing.
- Return clear notes that can become release-review messages.
- Avoid pretending a simple regex implements every packaging edge case.
- Keep version-channel checks local and deterministic.
- Do not use release labels to smuggle private environment names into public artifacts.

## 🧪 Practice Tasks

1. Add `1.0.0b2` to the sample list and predict the channel.
2. Write a release note that explains why a package is `0.7.0rc1`.
3. Add a warning when a local label contains the word `private`.
4. Explain why `0.6.0.post1` should not be used for a major feature release.

## ✅ Knowledge Check

1. What does a pre-release label communicate?
2. When is a post-release label appropriate?
3. Why are development releases not normal public releases?
4. Why should local labels be used carefully?
5. Why should versions not be sorted as plain strings?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: testing before final, alpha, beta, rc
END

QUESTION 2
BEGIN
  CONSIDER: correction after final, documentation, packaging fix
END

QUESTION 3
BEGIN
  CONSIDER: work in progress, unstable expectation, internal signal
END

QUESTION 4
BEGIN
  CONSIDER: environment-specific, public leakage, advanced workflow
END

QUESTION 5
BEGIN
  CONSIDER: numeric comparison, pre-release order, packaging rules
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: re](https://docs.python.org/3.14/library/re.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Python Packaging User Guide: Version specifiers](https://packaging.python.org/specifications/version-specifiers/)
- [PEP 440: Public version identifiers](https://peps.python.org/pep-0440/#public-version-identifiers)

## 🧭 Takeaways

- Version suffixes communicate release intent.
- Beginner releases should prefer clear final labels unless a special workflow exists.
- Full version comparison belongs to packaging-aware tools, not string sorting.

