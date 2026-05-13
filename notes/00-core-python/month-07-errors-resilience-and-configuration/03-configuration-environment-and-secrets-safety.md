# 03 - Configuration, Environment, and Secrets Safety

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain configuration in everyday language.
- Separate non-secret settings from secrets.
- Load TOML configuration with `tomllib`.
- Read required values from `os.environ` without leaking them.
- Validate URLs, timeouts, and cache paths before the main program runs.
- Write tests that prove configuration failures are clear, safe, and early.
- Describe the Python 3.14 environment-variable caveats that matter for reliable programs.

## 🧠 Layman Explanation

Configuration is the set of knobs a program reads before it starts working. Instead of changing code every time the API URL, timeout, cache folder, or retry limit changes, you put those choices in a controlled place.

Secrets are different. A secret is a value that can grant access or reveal private data. A token, password, private key, session cookie, or customer-specific credential should not be committed into lesson projects, sample repositories, screenshots, logs, issue comments, or exception messages.

> Mental model: configuration tells the program how to behave; secrets prove what it is allowed to access.

A good configuration boundary does three jobs:

1. It reads settings from known places.
2. It validates them before risky work starts.
3. It reports safe messages that help the user fix the problem without revealing private values.

## 🌍 Why This Matters

Real teams run the same program in different places:

- a developer laptop;
- a test environment;
- a production server;
- a scheduled automation runner;
- a CI job;
- a temporary support machine.

The code should stay mostly the same. Configuration changes by environment. Secrets are supplied outside the repository so a leaked repository does not become a leaked system.

For this month's robust API data fetcher, configuration decides ordinary behavior: the base API URL, cache path, timeout, retry limit, and output mode. A secret, such as an API token, decides access. Mixing those categories creates avoidable incidents. A harmless-looking TOML file can be shared widely; a token cannot.

## 📚 Concept Walkthrough

| Item | Secret? | Example | Better Source | Validation Habit |
|---|---:|---|---|---|
| API base URL | Usually no | `https://api.example.com` | TOML config | Require HTTPS and expected host |
| Request timeout | No | `5.0` seconds | TOML config | Require positive, reasonable number |
| Retry limit | No | `3` attempts | TOML config | Require small non-negative integer |
| Cache path | Not secret, but may reveal context | `cache/latest.json` | TOML config | Keep inside project cache folder |
| API token | Yes | `pc_live_...` | Environment variable or secret manager | Require presence, never print value |
| Customer account ID | Often sensitive | `cust_123` | Secure store or environment | Avoid logs and screenshots |

Use files for ordinary settings. Use environment variables or a secret manager for secrets. This course uses environment variables because they are built into Python and easy to practice safely without live services.

## 🧭 Configuration Boundary Design

A configuration boundary should sit near startup, before the program opens network connections, moves files, writes cache data, or starts worker threads. After validation, the rest of the program should receive a plain object whose values are already safe to use.

| Layer | Responsibility | Should Not Do |
|---|---|---|
| File reader | Read TOML text or report file-level failure | Contact the API |
| Parser | Convert TOML into Python values | Trust the shape blindly |
| Validator | Check URL, timeout, retry limit, and cache path | Print tokens or raw private paths |
| Secret loader | Read required environment variables | Store secrets in TOML |
| Business logic | Use validated settings | Re-validate the same raw strings everywhere |

The goal is not to make startup complicated. The goal is to make bad startup impossible to ignore.

> Professional rule: after configuration is loaded, the main program should not wonder whether its settings are trustworthy.

## 💻 Code Example: Load And Validate TOML Settings

The standard library `tomllib` module reads TOML. It does not write TOML. The example below uses `tomllib.loads()` because the lesson keeps file reading and parsing easy to see.

```python
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse
import tomllib


class ConfigurationError(Exception):
    """Raised when application settings are missing or invalid."""


@dataclass(frozen=True, slots=True)
class FetcherSettings:
    api_base_url: str
    cache_path: Path
    timeout_seconds: float
    retry_limit: int


def require_https_url(value: object, setting_name: str) -> str:
    url = str(value or "").strip()
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ConfigurationError(f"{setting_name} must be an HTTPS URL")
    if parsed.username or parsed.password:
        raise ConfigurationError(f"{setting_name} must not include credentials")
    return url.rstrip("/")


def require_positive_float(value: object, setting_name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as error:
        raise ConfigurationError(f"{setting_name} must be a number") from error

    if number <= 0 or number > 60:
        raise ConfigurationError(f"{setting_name} must be between 0 and 60 seconds")
    return number


def require_small_integer(value: object, setting_name: str) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError) as error:
        raise ConfigurationError(f"{setting_name} must be an integer") from error

    if number < 0 or number > 5:
        raise ConfigurationError(f"{setting_name} must be between 0 and 5")
    return number


def load_settings(path: Path) -> FetcherSettings:
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except OSError as error:
        raise ConfigurationError(f"Could not read settings file: {path.name}") from error
    except tomllib.TOMLDecodeError as error:
        raise ConfigurationError(f"Settings file is not valid TOML: {path.name}") from error

    api_base_url = require_https_url(data.get("api_base_url"), "api_base_url")
    timeout_seconds = require_positive_float(data.get("timeout_seconds", 5.0), "timeout_seconds")
    retry_limit = require_small_integer(data.get("retry_limit", 2), "retry_limit")
    cache_path = Path(str(data.get("cache_path", "cache/latest.json")))

    return FetcherSettings(
        api_base_url=api_base_url,
        cache_path=cache_path,
        timeout_seconds=timeout_seconds,
        retry_limit=retry_limit,
    )
```

The settings are validated before the program makes a network request. The messages name the broken setting, not a secret value.

## 🔐 Reading A Secret From The Environment

Environment variables are process-level key-value strings. Python exposes them through `os.environ`, which behaves like a mapping.

```python
import os


def load_api_token(variable_name: str = "PYCOURSE_API_TOKEN") -> str:
    token = os.environ.get(variable_name, "").strip()
    if not token:
        raise ConfigurationError(f"Missing required environment variable: {variable_name}")
    return token
```

The error names the missing variable but never prints the token value. That is deliberate. When a token is missing, the user needs to know which variable to set. When a token is present but wrong, printing it still does not help the user and can create a leak.

### Python 3.14 Environment Caveat

Python captures `os.environ` when the `os` module is first imported. Changes made from inside Python by editing `os.environ` are reflected in that mapping. Changes made outside the process after Python has already started may not appear automatically.

Python 3.14 adds `os.reload_environ()` to refresh the cached environment, but the official documentation warns that it is not thread-safe. A beginner-friendly rule is:

- read required environment variables during startup;
- pass validated settings into the rest of the program;
- avoid reloading environment variables while worker threads or async tasks are running;
- do not use environment reloads as a substitute for a clear configuration lifecycle.

This matters because configuration should be predictable. A program that changes secrets halfway through a run is harder to test, debug, and audit.

## 🧾 Example TOML File

```toml
api_base_url = "https://api.example.com"
cache_path = "cache/latest-products.json"
timeout_seconds = 5.0
retry_limit = 2
```

Do not put API tokens in this file. In a real repository, include a safe sample such as `settings.example.toml` and document the required environment variable names.

The sample file should be useful enough to run local tests, but fake enough to share:

| File | Purpose | Commit To Git? |
|---|---|---:|
| `settings.example.toml` | Shows required non-secret keys with fake values | Yes |
| `settings.local.toml` | Developer-specific local settings | Usually no |
| `.env` | Often used by tools to load environment variables | Usually no |
| README instructions | Explains variable names and setup steps | Yes |

## 🛡️ Validating URLs And Hosts

Checking that a URL starts with `https://` is useful, but it is not the whole policy. A robust fetcher should also know which host it expects to call.

```python
from urllib.parse import urlparse


ALLOWED_API_HOSTS = {"api.example.com", "sandbox.example.com"}


def validate_api_base_url(raw_url: str) -> str:
    parsed = urlparse(raw_url.strip())
    if parsed.scheme != "https":
        raise ConfigurationError("api_base_url must use HTTPS")
    if parsed.hostname not in ALLOWED_API_HOSTS:
        raise ConfigurationError("api_base_url host is not allowed")
    if parsed.username or parsed.password:
        raise ConfigurationError("api_base_url must not include credentials")
    return parsed.geturl().rstrip("/")
```

This is a defensive habit. If a later version of the program reads a URL from a user-controlled file, host validation reduces the chance that the tool fetches an unintended internal or private location.

Do not turn this into live probing. In this course, examples stay local and fictional. The lesson is about validating configuration before making requests, not scanning networks or testing real systems.

## 📁 Keeping Cache Paths Inside The Project

Configurable paths are convenient, but they can become dangerous if a config file can point anywhere. A cache path should stay inside a known cache directory.

```python
from pathlib import Path


def resolve_cache_path(project_root: Path, configured_path: str) -> Path:
    cache_root = (project_root / "cache").resolve()
    candidate = (project_root / configured_path).resolve()

    if candidate == cache_root or cache_root in candidate.parents:
        return candidate

    raise ConfigurationError("cache_path must stay inside the project cache folder")
```

This function does not create or delete files. It only decides whether the path is acceptable. That makes it easy to test without touching real user data.

Be careful with symlinks, permissions, and race conditions when a real program later writes files. Path validation is a required gate, not a magic shield against every filesystem risk.

## 🧪 Testing Configuration Failures

Configuration code deserves tests because startup failures are easy to forget until deployment day.

```python
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class ConfigurationTests(unittest.TestCase):
    def test_invalid_url_is_rejected_with_safe_message(self) -> None:
        with TemporaryDirectory() as temp_dir:
            settings_path = Path(temp_dir) / "settings.toml"
            settings_path.write_text(
                'api_base_url = "http://api.example.com"\n'
                'cache_path = "cache/latest.json"\n'
                'timeout_seconds = 5.0\n',
                encoding="utf-8",
            )

            with self.assertRaises(ConfigurationError) as caught:
                load_settings(settings_path)

        self.assertIn("api_base_url", str(caught.exception))
        self.assertNotIn("http://api.example.com", str(caught.exception))

    def test_cache_path_cannot_escape_project_cache(self) -> None:
        with TemporaryDirectory() as temp_dir:
            project_root = Path(temp_dir)

            with self.assertRaises(ConfigurationError):
                resolve_cache_path(project_root, "../private/customer-data.json")
```

These tests check behavior, not implementation trivia:

- invalid URL policy is enforced;
- the message names the setting safely;
- a configured cache path cannot escape the project cache folder;
- temporary directories keep the test away from real files.

## 🔎 Startup Review Checklist

Use this checklist before a program does real work.

| Setting | Validation Question | Failure Policy |
|---|---|---|
| URL | Is it HTTPS and an expected host? | Stop startup |
| Timeout | Is it positive and reasonably small? | Stop startup |
| Retry limit | Is it within a small allowed range? | Stop startup |
| Cache path | Is it inside the project cache folder? | Stop startup |
| Token variable | Is the variable present and non-blank? | Stop startup |
| Log output | Does it avoid secret values and private full paths? | Fix before release |

Configuration should fail early. A program that starts with invalid settings usually fails later in a more confusing way.

## 🧯 Debugging Investigation

When configuration fails in a confusing way, investigate in layers:

1. Identify the source: TOML file, environment variable, command-line option, default value, or test fixture.
2. Confirm the setting name, not the secret value.
3. Check whether the value was parsed into the expected Python type.
4. Check whether validation is too loose, too strict, or happening too late.
5. Add one test that reproduces the failure with fake values.
6. Check error messages for tokens, raw payloads, full private paths, or internal hostnames before sharing them.

This keeps debugging disciplined. Printing every environment variable or the full config dictionary is tempting, but it is a privacy mistake.

## 🔐 Safety And Reliability Lens

Configuration and secret handling are security-sensitive:

- Never commit real tokens.
- Never paste secrets into lessons, screenshots, issue comments, or AI prompts.
- Never log secret values.
- Prefer HTTPS URLs for API examples.
- Validate host names before fetching configured URLs.
- Keep cache paths controlled so config cannot overwrite arbitrary files.
- Keep environment variable names stable and documented.
- Avoid global configuration objects that tests can accidentally mutate.
- Avoid reading secrets deep inside business logic.
- Treat authentication, permission, and integrity failures as stop conditions unless a documented policy says otherwise.

## ⚠️ Common Mistakes

- Hardcoding tokens in Python files.
- Printing all environment variables while debugging.
- Letting any configured URL be fetched without host validation.
- Treating missing configuration as a warning.
- Using a timeout value of `0` or an extremely large number by accident.
- Keeping only a real config file and no safe example file.
- Reading environment variables in many unrelated functions instead of one startup boundary.
- Using a `.env` file without adding it to `.gitignore`.
- Putting credentials into URLs such as `https://user:password@example.com`.
- Assuming path validation removes every race-condition or symlink risk.

## 💡 Reminder

Configuration belongs outside business logic. Secrets belong outside the repository. Validation belongs before the program touches the network or writes files.

## 🧼 Clean-Code Lens

- Load settings once near program startup.
- Store validated settings in a frozen dataclass.
- Keep parsing, validation, secret loading, and business logic separate.
- Name environment variables clearly.
- Provide sample config with fake values.
- Test missing, malformed, and unsafe settings.
- Keep error messages safe to paste into a support ticket.
- Pass settings as function arguments instead of relying on hidden global state.
- Keep URL and path validation in small functions that can be tested directly.

## 📋 Review Rubric

Use this rubric when reviewing configuration code.

| Level | Evidence |
|---|---|
| Needs work | Secrets are stored in files, messages leak values, and settings are read throughout the program. |
| Acceptable | Settings load at startup, required values are checked, and secrets are kept out of committed files. |
| Professional | URL, timeout, retry, cache-path, and secret boundaries are validated and tested with safe messages. |
| Advanced | Configuration policy aligns with deployment, CI, logging, incident response, and support workflows. |

If a setting can change program behavior, it needs a validation rule. If a value can grant access, it needs a secret-handling rule.

## 🧪 Practice Tasks

1. Create a safe `settings.example.toml` for an API fetcher.
2. Write a settings dataclass with URL, cache path, timeout, and retry-limit fields.
3. Write validation rules for HTTPS URL, allowed host, positive timeout, and small retry limit.
4. Write a function that reads an API token from an environment variable without printing the token.
5. Explain why the token should not be stored in TOML for this course project.
6. Add a `resolve_cache_path()` function that keeps cache output inside a project `cache/` folder.
7. Write a test proving an invalid URL fails before the program makes a network request.
8. Write a test proving a missing token error names the variable but not any token-like value.
9. Draft a short README setup section that documents fake config values and required environment variable names.

## ✅ Knowledge Check

1. What is the difference between configuration and a secret?
2. Why should settings be validated before the main program runs?
3. Why is `settings.example.toml` safer than committing a real settings file?
4. What should an error message say when an API token is missing?
5. Why should URL and cache-path configuration be restricted?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: fake HTTPS URL, cache path, timeout, retry limit, no token
END

TASK 2
BEGIN
  CONSIDER: dataclass, frozen, slots, typed fields, Path
END

TASK 3
BEGIN
  CONSIDER: urlparse, scheme, allowed host, numeric bounds
END

TASK 4
BEGIN
  CONSIDER: os.environ.get, strip, missing variable error, variable name only
END

TASK 5
BEGIN
  CONSIDER: repository leak, logs, screenshots, access risk
END

TASK 6
BEGIN
  CONSIDER: project root, cache root, resolve, parents, reject escape
END

TASK 7
BEGIN
  CONSIDER: TemporaryDirectory, fake TOML, assertRaises, no network call
END

TASK 8
BEGIN
  CONSIDER: missing env var, safe message, no token value
END

TASK 9
BEGIN
  CONSIDER: example TOML, environment variable names, fake values, .gitignore note
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: behavior knobs versus access values, fail early, fake sample, variable name only, SSRF and overwrite risk
END
```

## 🔗 Resources

- [Python 3.14 `tomllib` documentation](https://docs.python.org/3.14/library/tomllib.html)
- [Python 3.14 `os.environ` documentation](https://docs.python.org/3.14/library/os.html#os.environ)
- [Python 3.14 `os.reload_environ()` documentation](https://docs.python.org/3.14/library/os.html#os.reload_environ)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `urllib.parse` documentation](https://docs.python.org/3.14/library/urllib.parse.html)
- [The Twelve-Factor App: Config](https://12factor.net/config)

## 🧭 Takeaways

- Configuration changes behavior without changing code.
- Secrets should not live in repository files, logs, screenshots, or exception messages.
- TOML is useful for small standard-library configuration files, but `tomllib` reads rather than writes TOML.
- Environment variables are a basic way to supply secrets, but they should be read through a clear startup boundary.
- Python 3.14 includes `os.reload_environ()`, but environment reloads are not thread-safe and should not replace a predictable configuration lifecycle.
- Validate URLs, paths, timeouts, and retry limits early.
- Tests should prove both failure behavior and message safety.
