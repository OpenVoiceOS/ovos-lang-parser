# API

<!-- agent-hint
covers: the public functions and LANGS, the match steps, the errors and the limits
source: ovos_lang_parser/__init__.py, test/test_lang_parser.py
generated: no
verify: python3 docs/check_examples.py
see: coverage.md, extending.md
-->

This page shows how to find a language name in a text and how to name a language code.
It also gives each public function, the match steps and the limits.

## Find the language that a text names

```python
from ovos_lang_parser import extract_langcode

extract_langcode("translate this into Brazilian Portuguese", "en")  # ('pt-br', 1.0)
extract_langcode("please use American English here", "en")          # ('en-us', 1.0)
extract_langcode("12345", "en")                                     # ('', 0.0)
```

The second argument is the language of the text. The code in the answer can be any language.

Compare the confidence with a threshold before you act on the code.
The routing script, [`examples/routing.py`](../examples/routing.py), accepts 0.7 or more:

```python
code, confidence = extract_langcode("switch the voice to Brazilian Portuguese", "en")
if confidence >= 0.7:
    print(code)
```

## Find every language name in a text

```python
from ovos_lang_parser import extract_language

extract_language("speak in German", "en")  # [{'span': [9, 15], 'surface': 'German', 'value': {'code': 'de', 'name': 'Deutsch'}}]
extract_language("fala em japonês", "pt")  # [{'span': [8, 15], 'surface': 'japonês', 'value': {'code': 'ja', 'name': '日本語'}}]
```

Each entry holds these fields. They follow the `language` slot type of OVOS-INTENT-1, section 5.6.

| Field | Content |
| :--- | :--- |
| `span` | The start and the end of the name in `text`, in characters. The end is not included |
| `surface` | `text[start:end]` |
| `value.code` | The BCP-47 code, in lowercase |
| `value.name` | The name of the primary language in its own language, or `None` |

`value.name` comes from the wordlist that matches the code, else from CLDR.
When the library takes the name from the wordlist of a related language, the name is in that language. See [issue #58](https://github.com/OpenVoiceOS/ovos-lang-parser/issues/58).

## Name a language code

```python
from ovos_lang_parser import pronounce_lang

pronounce_lang("de", "pt")      # 'Alemão'
pronounce_lang("de-at", "en")   # 'German'
pronounce_lang("mwl", "en")     # 'Mirandese'
pronounce_lang("iw", "en")      # 'Hebrew'
pronounce_lang("xx", "en")      # 'xx'
```

The function uses the first of these that exists:

1. The name of the full tag in the wordlist.
2. The name of the base language in the wordlist. `de-at` gets the name of `de`.
3. The CLDR display name, from `langcodes`. `mwl` is not in the `en` wordlist and gets its CLDR name.
4. The code that you gave, unchanged.

## How `extract_langcode` matches

```mermaid
flowchart TD
    A["text"] --> B{"a wordlist name is in the text<br/>as whole words?"}
    B -- yes --> C["code of the name, confidence 1.0"]
    B -- no --> D["fuzzy match of the text<br/>against each wordlist name"]
    D --> E{"score is 0.9 or more?"}
    E -- yes --> F["code and score from the wordlist"]
    E -- no --> G{"CLDR knows the text as a name,<br/>with a higher score of 0.9 or more?"}
    G -- yes --> H["CLDR code and score"]
    G -- no --> I{"score is 0?"}
    I -- yes --> J["empty code, confidence 0.0"]
    I -- no --> F
```

1. **Whole words.** The text and the names are compared without case. The words must be equal.
   The name with the most words wins. `American English` wins over `English`.
   Between two names with the same number of words, the first one in the text wins.
2. **Fuzzy match.** `match_one` of `ovos-utils` scores the whole text against each name.
   With `rapidfuzz` it uses the token set ratio. Without `rapidfuzz` it uses `difflib`, so the scores differ.
3. **CLDR names.** `langcodes.find` covers languages that the wordlist does not hold.
   The step compares the whole text with the name, so it works when the text is only the name:

```python
extract_langcode("Mirandese", "en")  # ('mwl', 1.0)
```

## Reference

Import each name from `ovos_lang_parser`.

### `extract_langcode(text: str, lang: str) -> Tuple[str, float]`

Returns `(code, confidence)`. The confidence is from 0 to 1.
A text that is blank or not a string gives `('', 0.0)`.

### `extract_language(text: str, lang: str) -> List[Dict]`

Returns one entry for each wordlist name in the text, in text order. Entries do not overlap.
The longest name takes its words first. A text that is blank or not a string gives `[]`.

### `pronounce_lang(lang_code: str, lang: str) -> str`

Returns the name of `lang_code` in the language `lang`.
When the wordlist holds several names for a code, the function returns the first one.
A `lang_code` that is not a string comes back unchanged.

### `get_lang_data(lang: str) -> Dict[str, str]`

Returns the `{name: code}` table of the wordlist for `lang`. Each name of each code is a key.

```python
from ovos_lang_parser import get_lang_data

get_lang_data("en")["German"]  # 'de'
```

### `LANGS`

The sorted list of the languages that have a wordlist. [Coverage](coverage.md) shows each one.

## The `lang` argument

`lang` is the language of the names, not the language that they name.
The library selects a wordlist with `closest_lang` of `ovos-spec-tools`, which uses the CLDR language distance.
Thus `pt-br` uses `pt`, and `en-US` uses `en`.
A related language can also match: `gsw` (Swiss German) uses `de`, and `arz` (Egyptian Arabic) uses `ar`.

When no wordlist is close enough, the call raises `ValueError`.
`extract_language` returns `[]` for a blank text before it reads `lang`.

## Codes

Codes come back in lowercase. Old codes change to the current code: `iw` to `he`, `jw` to `jv` and `mo` to `ro`.
A region or a private-use part stays in the tag.

## Limits

- The whole-word step splits the text at spaces. A name with punctuation on it, such as `German.`, is not equal to `German`.
  `extract_language` then finds no entry, and `extract_langcode` goes to the fuzzy match. Remove punctuation before the call. See [issue #56](https://github.com/OpenVoiceOS/ovos-lang-parser/issues/56).
- The whole-word step does not read the context. A word that is also a language name matches.
  `Afar` is the English name of `aa`.
- The fuzzy match changes the text to lowercase, but not the wordlist names. A capital letter in a name lowers the score. See [issue #57](https://github.com/OpenVoiceOS/ovos-lang-parser/issues/57).
- The fuzzy match gives a code for almost any text. A low confidence means that the text can have no language name.
- `extract_language` finds only the names that a wordlist holds. It does not search the CLDR names.

---
[← Prev](index.md) · [Home](index.md) · [Next →](coverage.md)
