# ovos-lang-parser documentation

<!-- agent-hint
covers: the reading order of the docs pages
source: ovos_lang_parser/__init__.py, ovos_lang_parser/res/
generated: no
verify: python3 docs/check_examples.py
see: api.md, coverage.md, extending.md
-->

Turn a spoken or written language name into a BCP-47 code, and a code into a name.

The package has wordlists for 21 languages.

```python
from ovos_lang_parser import extract_langcode

extract_langcode("Portuguese", "en")  # ('pt', 1.0)
```

The [README](../README.md) gives the install command.

| Page | What you get there |
| :--- | :--- |
| [API](api.md) | Each function, the match steps and the limits |
| [Coverage](coverage.md) | The wordlists and the language tags that use them |
| [Add a language](extending.md) | The wordlist format and the tests that it must pass |
