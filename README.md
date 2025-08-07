# YaPS: Yet Another Persian Stemmer

YaPS is an advanced, rule-based stemmer for the Persian (Farsi) language, designed to be simple, efficient, and accurate. It is built with a multi-stage process to avoid over-stemming and handle various linguistic nuances of Persian.

## Features

- Rule-based logic for high performance.
- Multi-stage suffix and prefix removal to prevent over-stemming.
- Handles common plural forms (`ها`, `ان`, `جات`, `ات`).
- Manages possessive pronouns and verb endings.
- Includes post-stemming rules to correct common artifacts (e.g., `پرندگ` -> `پرنده`).
- No external dependencies required.

## Installation

You can install YaPS via pip:

```bash
pip install yaps-persian-stemmer
```

## Usage

Using the stemmer is straightforward.

```python
from yaps import RichPersianStemmer

# Create an instance of the stemmer
stemmer = RichPersianStemmer()

# A list of words to test
words = ["کتاب‌ها", "دانشگاهیان", "می‌روم", "بهترین‌ها", "اندیشه‌اش"]

for word in words:
    stemmed_word = stemmer.stem(word)
    print(f"'{word}' -> '{stemmed_word}'")

# Output:
# 'کتاب‌ها' -> 'کتاب'
# 'دانشگاهیان' -> 'دانشگاه'
# 'می‌روم' -> 'رفت'
# 'بهترین‌ها' -> 'بهتر'
# 'اندیشه‌اش' -> 'اندیشه'
```