"""Portable translations tied to the exact source file and target language."""

import hashlib
from html.parser import HTMLParser

import local_ai
from storage import load, safe_file, write_json


LANGUAGES = ('fr', 'en')


class NoteText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag == 'li':
            self.parts.append('- ')
        elif tag == 'br':
            self.parts.append('\n')

    def handle_endtag(self, tag):
        if tag in ('div', 'p', 'li', 'ul', 'ol'):
            self.parts.append('\n')


def language(root):
    path = root / 'records/translation-settings.json'
    return load(path).get('language', 'fr') if path.exists() else 'fr'


def set_language(root, target):
    if target not in LANGUAGES:
        raise ValueError('Choisissez le français ou l’anglais.')
    write_json(root / 'records/translation-settings.json', {'language': target})


def translation(root, entry, target, raw):
    path = translation_path(root, entry, target)
    if path.exists():
        saved = load(path)
        if saved['source_sha256'] == hashlib.sha256(raw).hexdigest():
            return saved['text']
    return None


def translation_path(root, entry, target):
    name = hashlib.sha256(entry['id'].encode()).hexdigest()
    if target == 'timeline':
        return safe_file(root, f'records/timeline/{name}.json')
    return safe_file(root, f'records/translations/{name}-{target}.json')


def translate_notebook(root, entries, target, model, job):
    if model not in local_ai.models():
        raise ValueError('Choisissez un modèle local installé dans Ollama.')
    for entry in entries:
        try:
            source = safe_file(root, entry['file'])
            raw = source.read_bytes()
            if translation(root, entry, target, raw) is not None:
                continue
            text = raw.decode('utf-8-sig').replace('\r\n', '\n')
            if text.startswith('---\n'):
                text = text.split('---', 2)[-1].strip()
            if entry.get('attachments'):
                text = text.rsplit('\n## Fichiers associés\n', 1)[0]
            if entry.get('body_format') == 'rich':
                parser = NoteText()
                parser.feed(text)
                parser.close()
                text = ''.join(parser.parts).strip()
            output = (local_ai.timeline_summary(model, text) if target == 'timeline'
                      else local_ai.translate(model, text, target))
            path = translation_path(root, entry, target)
            path.parent.mkdir(exist_ok=True)
            write_json(path, {'source_sha256': hashlib.sha256(raw).hexdigest(), 'text': output, 'model': model})
        except (ValueError, OSError) as error:
            job['failed'] += 1
            job['last_error'] = str(error)
            # Stop on connection/model failures. A retry resumes from saved translations.
            if isinstance(error, ValueError):
                raise
        finally:
            job['completed'] += 1
