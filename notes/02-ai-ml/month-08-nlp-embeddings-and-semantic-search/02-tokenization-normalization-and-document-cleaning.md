# Tokenization, Normalization, And Document Cleaning

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain tokenization and normalization in everyday language.
- Clean small text examples without destroying useful meaning.
- Compare simple Python tokenization with library vectorizer behavior.
- Avoid unsafe cleaning choices that leak or hide important evidence.
- Prepare text for later TF-IDF search.

## 🧠 Layman Explanation

Tokenization is cutting text into pieces that a program can count or compare. Normalization is making similar-looking pieces easier to match. For example, `"Password!"`, `"password"`, and `"PASSWORD"` should usually count as the same word in a basic help-desk search.

Cleaning text is like preparing ingredients before cooking. You remove dirt, but you do not throw away the food. In NLP, aggressive cleaning can remove important signals such as product codes, error numbers, negation words, or dates.

> Key mental model: clean text enough to compare it, but not so much that you erase meaning.

## 🌍 Why This Matters

Professional NLP work often fails quietly because preprocessing rules are careless. A job candidate who can explain the tradeoff is stronger than one who blindly lowercases, removes all punctuation, and deletes every short word.

Support search, legal search, medical search, finance search, and security search all have domain-specific tokens. An error code such as `E1042` may matter more than a common word.

## 📚 Concept Walkthrough

| Step | Plain Meaning | Risk |
|---|---|---|
| Lowercasing | Treat `Login` and `login` alike | May hide case-sensitive codes |
| Punctuation handling | Split or remove symbols | May damage `C++`, `3.14`, or ticket IDs |
| Stop words | Common words like `the` or `and` | May remove negation such as `not` |
| Minimum token length | Ignore tiny fragments | May drop product names or codes |
| Redaction | Replace sensitive values | May remove evidence needed for internal review |

For this course, use simple cleaning rules you can explain. Later, specialized libraries can handle more languages and edge cases, but the judgment remains the same.

## 💻 Code Example

```python
import re


SENSITIVE_PATTERNS = [
    re.compile(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}"),
    re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
]


def redact_sensitive_text(text: str) -> str:
    redacted = text
    for pattern in SENSITIVE_PATTERNS:
        redacted = pattern.sub("[REDACTED]", redacted)
    return redacted


def simple_tokens(text: str) -> list[str]:
    redacted = redact_sensitive_text(text)
    return re.findall(r"[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)?", redacted.lower())


sample = "User pat@example.com cannot reset password. Error E1042 appears."
print(simple_tokens(sample))
```

This example deliberately redacts email-like values before tokenization. It keeps simple hyphenated terms and alphanumeric error codes because those may be useful in support documents.

## ⚠️ Common Mistakes

- Removing product IDs, error codes, and version numbers because they contain digits.
- Logging raw user text while debugging cleaning rules.
- Using one English-only rule set for every language and locale.
- Removing negation words and changing the meaning of a sentence.
- Forgetting that the vectorizer may apply its own token pattern after your cleaning step.

## 💡 Reminder

Every cleaning rule is a tradeoff. Write down what it protects and what it may damage.

## 🧼 Clean-Code Lens

- Keep redaction separate from tokenization.
- Store patterns as named constants.
- Use small pure functions that are easy to test.
- Add examples for sensitive values, product codes, and empty input.
- Avoid printing raw private text in logs or error messages.

## 🧪 Practice Tasks

1. Add a pattern that redacts phone numbers in the form `(555) 123-4567`.
2. Add a test example that confirms `E1042` remains searchable.
3. Explain why `not able to login` should be handled carefully.
4. Create two sample documents where punctuation changes the meaning.
5. Write a short rule note for what your tokenizer supports and does not support.

## ✅ Knowledge Check

1. What is tokenization?
2. Why can normalization improve search?
3. What is one danger of removing every token with a number?
4. Why should redaction happen before logs or public reports?
5. What does it mean to document a preprocessing tradeoff?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: regex pattern, replacement marker, safe examples
END

TASK 2
BEGIN
  CONSIDER: sample text, simple_tokens result, expected code token
END

TASK 3
BEGIN
  CONSIDER: negation, opposite meaning, stop-word caution
END

TASK 4
BEGIN
  CONSIDER: version numbers, product names, language symbols
END

TASK 5
BEGIN
  CONSIDER: accepted characters, redaction, known limitations
END
```

## 🔗 Resources

- [Python 3.14 documentation: `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 documentation: String methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [scikit-learn documentation: `TfidfVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [scikit-learn user guide: Text feature extraction](https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction)

## 🧭 Takeaways

- Tokenization turns text into comparable pieces.
- Normalization helps matching but can erase useful detail.
- Redaction and preprocessing rules must be explicit.
- Simple Python cleaning functions are useful because they are testable.
