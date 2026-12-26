# ovos-lang-parser

<!-- agent-hint
covers: what the library does, how to install it, one quickstart and the public names
source: ovos_lang_parser/__init__.py, requirements.txt, test/test_lang_parser.py, examples/
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

`ovos-lang-parser` finds a language name in a text and gives its BCP-47 code.
It also gives the name of a language code. The text and the name can be in any of 21 languages.

The library has its wordlists inside the package. It loads no model and makes no network call.

## Install

```bash
uv pip install --prerelease=allow ovos-lang-parser
```

Use the flag, because `extract_language` and some of the wordlists are only in prereleases.

The fuzzy match uses [rapidfuzz](https://pypi.org/project/rapidfuzz/) when it is installed.
The install above does not add it. Without it, the fuzzy match uses `difflib` from the Python standard library
and writes an error line to the log. To add it:

```bash
uv pip install "rapidfuzz>=3.6,<4.0"
```

## Quickstart

```python
from ovos_lang_parser import extract_langcode, pronounce_lang

# the second argument is the language of the text
extract_langcode("translate this into Brazilian Portuguese", "en")  # ('pt-br', 1.0)
extract_langcode("quiero aprender japonés", "es")                   # ('ja', 1.0)

# the second argument is the language of the answer
pronounce_lang("de", "pt")      # 'Alemão'
pronounce_lang("pt-br", "en")   # 'Brazilian Portuguese'
```

`extract_langcode` returns a code and a confidence from 0 to 1.
It can return a code for a text that names no language, so compare the confidence with a threshold.

## Public names

| Name | What it does |
| :--- | :--- |
| `extract_langcode` | Gives the code and the confidence for the language that a text names |
| `extract_language` | Gives each language name in a text, with its position and code |
| `pronounce_lang` | Gives the name of a language code |
| `get_lang_data` | Gives the `{name: code}` table of one wordlist |
| `LANGS` | Lists the languages that have a wordlist |

## Example scripts

Each script runs from a checkout of this repository, in an environment that has the package installed.

| Script | What it shows |
| :--- | :--- |
| [`examples/ner_language_mentions.py`](examples/ner_language_mentions.py) | Find the language that a sentence names |
| [`examples/routing.py`](examples/routing.py) | Select an engine from the language that a user names |
| [`examples/normalization.py`](examples/normalization.py) | Reduce names in several languages to one code |

## Documentation

| Page | What you get there |
| :--- | :--- |
| [API](docs/api.md) | Each function, the match steps and the limits |
| [Coverage](docs/coverage.md) | The wordlists and the language tags that use them |
| [Add a language](docs/extending.md) | The wordlist format and the tests that it must pass |
| [OpenVoiceOS technical manual](https://openvoiceos.github.io/beta-technical-manual/lang-parser/) | The library in the OpenVoiceOS system |

## License

Apache 2.0. See [LICENSE](LICENSE).
