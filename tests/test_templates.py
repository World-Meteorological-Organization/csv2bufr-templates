"""
Checks every template in templates/ against the installed csv2bufr:

* the template validates against the schema it conforms to;
* template ids are unique;
* each template has a documentation page, and is listed in README.md;
* the title and version of the documentation page match the template's
  label and version;
* the sample data named on the documentation page encodes without errors.

The documentation pages are the source for which sample goes with which
template (the ``:Template:`` and ``:Sample data:`` fields).
"""
import json
import re
from pathlib import Path

import pytest
from csv2bufr import transform
from csv2bufr.templates import validate_template

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = sorted((ROOT / 'templates').glob('*.json'))
SAMPLES = ROOT / 'samples'
DOC_PAGES = sorted((ROOT / 'docs' / 'source' / 'templates').glob('*.rst'))


def _field(text: str, name: str):
    match = re.search(rf'^:{name}:\s*(.+)$', text, re.MULTILINE)
    return match.group(1).strip() if match else None


def _doc_pages() -> dict:
    """Documentation page fields, keyed by template file name."""
    pages = {}
    for page in DOC_PAGES:
        text = page.read_text(encoding='utf-8')
        template = _field(text, 'Template')
        if not template:
            continue
        template = re.search(r'`([^`]+)`', template).group(1)
        sample = _field(text, 'Sample data') or ''
        sample = re.search(r':sample:`([^`]+)`', sample)
        pages[template] = {
            'page': page.name,
            'title': text.splitlines()[0].strip(),
            'version': (_field(text, 'Version')
                        or _field(text, 'Template version')),
            'sample': sample.group(1) if sample else None
        }
    return pages


DOCS = _doc_pages()
PAIRS = [(t, d['sample']) for t, d in DOCS.items() if d['sample']]


def _load(name: str) -> dict:
    with (ROOT / 'templates' / name).open(encoding='utf-8') as fh:
        return json.load(fh)


@pytest.mark.parametrize('path', TEMPLATES, ids=lambda p: p.name)
def test_template_valid(path):
    assert validate_template(_load(path.name))


def test_template_ids_unique():
    ids = {}
    for path in TEMPLATES:
        id_ = _load(path.name)['metadata']['id']
        assert id_ not in ids, f"{path.name} reuses the id of {ids[id_]}"
        ids[id_] = path.name


@pytest.mark.parametrize('path', TEMPLATES, ids=lambda p: p.name)
def test_template_documented(path):
    assert path.name in DOCS, \
        f"no page in docs/source/templates/ has :Template: {path.name}"
    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    assert path.name in readme, f"{path.name} is not listed in README.md"


@pytest.mark.parametrize('name', sorted(DOCS))
def test_doc_version_matches(name):
    doc_version = DOCS[name]['version']
    if doc_version is None:
        pytest.skip(f"{DOCS[name]['page']} gives no version")
    version = _load(name)['metadata']['version']
    assert doc_version == version, \
        f"{DOCS[name]['page']} gives version {doc_version}, " \
        f"{name} is version {version}"


@pytest.mark.parametrize('name', sorted(DOCS))
def test_doc_title_matches_label(name):
    label = _load(name)['metadata']['label']
    assert DOCS[name]['title'] == label, \
        f"{DOCS[name]['page']} is titled {DOCS[name]['title']!r}, " \
        f"{name} is labelled {label!r}"


@pytest.mark.parametrize('template,sample', PAIRS,
                         ids=[f'{t}-{s}' for t, s in PAIRS])
def test_sample_encodes(template, sample):
    path = SAMPLES / sample
    assert path.is_file(), f"sample {sample} not found in samples/"
    data = path.read_text(encoding='utf-8')
    results = list(transform(data, _load(template)))
    assert results, f"{sample} produced no output"
    errors = [str(e) for r in results
              for e in r.get('_meta', {}).get('result', {}).get('errors')
              or []]
    assert not errors, '\n'.join(errors)
    encoded = [r for r in results if r.get('bufr4')]
    assert len(encoded) == len(results), \
        f"{len(results) - len(encoded)} of {len(results)} results " \
        "have no BUFR message"
