import base64
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from pypdf import PdfReader, PdfWriter

import data_store as store
from project_request_pdf import FIELDS, FIELD_PREFIX, LEGACY_FIELDS, blank_form, read_form


ANSWERS = {
    'contact': 'Léa Exemple',
    'email': 'lea@example.org',
    'group': 'Atelier Démo',
    'participants': 'sam@example.org',
    'title': 'Analyse des séries d’images',
    'request': 'Comparer les séries.\nDonnées disponibles sur le stockage de test.',
    'objective': 'Mesurer une évolution.',
    'deliverable': 'Un tableau et des images annotées.',
    'metrics': 'Nombre de noyaux par image.',
    'data_description': '60 images 2D, deux conditions.',
    'data_formats': 'OME-TIFF, 16 bits.',
    'data_quality': 'Signal variable, quelques images annotées.',
    'activity_type': 'analysis',
    'validation': 'Comparer avec un comptage manuel indépendant.',
    'next_step': 'Recevoir cinq images représentatives.',
    'modalities': 'microscopie confocale',
    'software': 'fiji',
    'topics': 'segmentation',
}


def completed_form(language, *, flatten=False, password=None):
    writer = PdfWriter(clone_from=BytesIO(blank_form(language)))
    writer.update_page_form_field_values(
        None, {f'{FIELD_PREFIX}_{language}_{key}': value for key, value in ANSWERS.items()},
        auto_regenerate=False, flatten=flatten,
    )
    if flatten:
        writer.remove_annotations(subtypes='/Widget')
        writer.root_object.pop('/AcroForm')
    if password:
        writer.encrypt(password)
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def upload(raw):
    return {'name': 'Demande remplie.pdf', 'content': base64.b64encode(raw).decode('ascii')}


class ProjectRequestPdfTest(unittest.TestCase):
    def test_forms_are_fillable_and_both_languages_map_to_the_same_fields(self):
        for language in ('fr', 'en'):
            with self.subTest(language=language):
                raw = completed_form(language)
                fields = PdfReader(BytesIO(raw)).get_fields()
                self.assertEqual(set(fields), {f'{FIELD_PREFIX}_{language}_{key}' for key, *_ in FIELDS})
                reader = PdfReader(BytesIO(raw))
                self.assertEqual(len(reader.pages), 3)
                widgets = [ref.get_object() for page in reader.pages for ref in page['/Annots']]
                self.assertEqual(len(widgets), len(FIELDS))
                for widget in widgets:
                    self.assertEqual(widget['/V'], fields[widget['/T']]['/V'])
                    self.assertTrue(widget['/AP']['/N'].get_data())
                result = store.preview_request(upload(raw))
                self.assertEqual(result['text'], ANSWERS['request'])
                self.assertEqual(result['participants'], ANSWERS['participants'])
                self.assertEqual(result['suggestions'], {
                    key: value for key, value in ANSWERS.items() if key not in ('request', 'participants')
                })

    def test_original_one_page_form_is_still_accepted(self):
        from reportlab.pdfgen.canvas import Canvas

        output = BytesIO()
        canvas = Canvas(output)
        for index, (key, limit) in enumerate(LEGACY_FIELDS):
            canvas.acroForm.textfield(name=f'biome_request_v1_fr_{key}', value=key,
                                      x=20, y=30+36*index, maxlen=limit)
        canvas.showPage()
        canvas.save()
        preview = read_form(upload(output.getvalue()))
        self.assertEqual(preview['text'], 'request')
        self.assertEqual(preview['suggestions']['objective'], 'objective')
        self.assertNotIn('metrics', preview['suggestions'])

    def test_explains_blank_flattened_protected_and_broken_files(self):
        cases = [(blank_form('fr'), 'vide'), (completed_form('en', flatten=True), 'aplati'),
                 (completed_form('fr', password='demo'), 'protégé'), (b'%PDF-1.5\nbroken', 'illisible')]
        for raw, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                read_form(upload(raw))

    def test_creates_project_with_reviewed_answers_and_unaltered_pdf(self):
        original = completed_form('fr')
        with TemporaryDirectory() as folder:
            anchor = Path(folder) / '.catalog-anchor'
            source = upload(original)
            result = store.preview_request(source)
            self.assertEqual(store.project_catalog(anchor), {})
            item = store.create_project(anchor, {
                **result['suggestions'], 'request': result['text'], 'title': 'Titre relu',
                'objective': 'Objectif relu', 'source': source, 'require_new_contact_group': True,
                'modalities': ['microscopie confocale'], 'software': ['fiji'], 'topics': ['segmentation'],
            })
            root = store.project_catalog(anchor)[item['key']]
            document = store.read_project(root)
            self.assertEqual(item['title'], 'Titre relu')
            self.assertEqual(item['status'], 'Intake')
            self.assertEqual(document['project']['framing'], {
                'objective': 'Objectif relu', 'deliverable': ANSWERS['deliverable'],
                'metrics': ANSWERS['metrics'], 'data_description': ANSWERS['data_description'],
                'data_formats': ANSWERS['data_formats'], 'data_quality': ANSWERS['data_quality'],
                'next_step': ANSWERS['next_step'], 'validation': ANSWERS['validation'],
                'activity_type': 'analysis', 'modalities': ['Confocal microscopy'],
                'software': ['Fiji'], 'topics': ['Segmentation'],
            })
            entry, = document['entries']
            self.assertEqual(document['project']['description'], ANSWERS['request'])
            self.assertTrue(entry['text'].startswith(ANSWERS['request'] + '\n\n'))
            attachment, = entry['attachments']
            self.assertEqual((root / attachment['file']).read_bytes(), original)
            self.assertEqual(attachment['original_name'], source['name'])
            self.assertEqual(store.directory(anchor)['contacts'][0]['group_id'], document['project']['group_id'])
