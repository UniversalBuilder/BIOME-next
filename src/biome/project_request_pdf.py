
"""Generate and read the AcroForm shared with BIOME project requesters."""

import base64
from io import BytesIO
from pathlib import Path


MAX_PDF_BYTES = 5_000_000
FIELD_PREFIX = 'biome_request_v2'
LEGACY_FIELDS = (
    ('contact', 200), ('email', 254), ('group', 200), ('participants', 600),
    ('title', 200), ('request', 4000), ('objective', 1200), ('deliverable', 1200),
)
ACTIVITIES = (
    ('unspecified', 'À préciser ensemble', 'To be discussed'),
    ('consulting', 'Conseil', 'Consulting'),
    ('training', 'Formation', 'Training'),
    ('development', 'Développement de script ou de workflow', 'Script or workflow development'),
    ('analysis', 'Analyse de données', 'Data analysis'),
)

# Each field has a short question and, when needed, a hint outside the editable area.
PAGES = (
    (
        'Formuler la demande', 'Define your request',
        'Commencez par le besoin. Une estimation ou « à discuter » suffit pour ce qui reste incertain.',
        'Start with what you need. An estimate or "to be discussed" is fine for anything uncertain.',
        (
            ('contact', 200, 24, 'Votre nom complet', 'Your full name', '', ''),
            ('email', 254, 24, 'Votre adresse e-mail (facultatif)', 'Your email address (optional)', '', ''),
            ('group', 200, 24, 'Votre groupe, laboratoire ou service', 'Your group, lab or department', '', ''),
            ('participants', 600, 32, 'Autres personnes à associer au projet (facultatif)', 'Other people involved in the project (optional)',
             'Indiquez leurs adresses e-mail, séparées par des virgules.', 'Enter their email addresses, separated by commas.'),
            ('title', 200, 24, 'Titre court du projet', 'Short project title', 'Ex. Comptage de noyaux sur des images de fluorescence.', 'E.g. Counting nuclei in fluorescence images.'),
            ('request', 4000, 70, 'De quelle aide avez-vous besoin ?', 'What help do you need?',
             'Ex. Je compte les noyaux à la main. Je voudrais pouvoir refaire le comptage sur une nouvelle série.', 'E.g. I count nuclei by hand and would like to repeat the count on a new image set.'),
            ('objective', 1200, 54, 'À quelle question souhaitez-vous répondre ?', 'What question would you like to answer?',
             'Ex. Le nombre de noyaux par image diffère-t-il entre les conditions A et B ?', 'E.g. Does the number of nuclei per image differ between conditions A and B?'),
            ('metrics', 1200, 64, 'Que souhaitez-vous mesurer et à quelle échelle ?', 'What would you measure, and at what scale?',
             'Ex. Nombre de noyaux par image, puis valeur moyenne par échantillon. Précisez l’unité et ce qui sera comparé.', 'E.g. Nuclei count per image, then mean count per sample. Specify the unit and what you want to compare.'),
        ),
    ),
    (
        'Décrire les données', 'Describe your data',
        'Décrivez ce que vous avez déjà et ce qui reste à acquérir. Transmettez les gros fichiers séparément.',
        'Describe what you already have and what still needs to be collected. Send large files separately.',
        (
            ('data_description', 1200, 83, 'Quelles données, combien et comment sont-elles réparties ?', 'What data do you have, how much, and how is it organized?',
             'Ex. 60 images 2D, deux conditions, 3 échantillons par condition, 10 images par échantillon, environ 1 Go. Indiquez aussi les canaux, plans Z ou temps si pertinents.',
             'E.g. 60 2D images, two conditions, 3 samples per condition, 10 images per sample, about 1 GB. Include channels, Z slices or time points where relevant.'),
            ('data_formats', 1200, 75, 'Formats et informations disponibles', 'Formats and available metadata',
             'Ex. fichiers CZI bruts et exports OME-TIFF 16 bits, taille de pixel 0,3 µm, tableau CSV reliant chaque fichier à son échantillon et à sa condition.',
             'E.g. raw CZI files and 16-bit OME-TIFF exports, 0.3 µm pixel size, CSV linking each file to its sample and condition.'),
            ('data_quality', 1200, 75, 'Qualité et limites déjà observées', 'Quality and known limitations',
             'Ex. certaines images sont floues, des noyaux se touchent et le signal varie. Indiquez si vous avez des images représentatives, des cas difficiles ou des annotations.',
             'E.g. some images are blurry, nuclei touch and signal varies. Mention representative images, difficult cases or existing annotations.'),
            ('modalities', 600, 34, 'Modalités d’imagerie (facultatif)', 'Imaging modalities (optional)',
             'Ex. microscopie confocale, ou indiquez une autre modalité. Séparez les entrées par des virgules.',
             'E.g. confocal microscopy, or name another modality. Separate entries with commas.'),
            ('software', 600, 34, 'Logiciels déjà utilisés (facultatif)', 'Software already used (optional)', 'Ex. Fiji, QuPath. Indiquez la version si elle est utile.', 'E.g. Fiji, QuPath. Include the version if relevant.'),
            ('topics', 600, 34, 'Types d’analyse envisagés (facultatif)', 'Types of analysis you are considering (optional)',
             'Ex. segmentation pour délimiter les noyaux, comptage pour les dénombrer.', 'E.g. segmentation to outline nuclei, counting to find how many there are.'),
        ),
    ),
    (
        'Préparer la suite', 'Plan the next steps',
        'Ces réponses servent de point de départ pour convenir du travail et de ce que vous recevrez.',
        'These answers help agree on the work and what you will receive.',
        (
            ('activity_type', 40, 26, 'Quel type d’aide vous serait le plus utile ?', 'Which type of help would be most useful?',
             'Vous pouvez laisser « À préciser ensemble ».', 'You can leave this as "To be discussed".'),
            ('deliverable', 1200, 85, 'Qu’aimeriez-vous recevoir à la fin ?', 'What would you like to receive?',
             'Ex. un CSV avec un comptage par image, des images annotées pour vérifier les résultats et une courte procédure pour relancer l’analyse.',
             'E.g. a CSV with counts per image, annotated images to check the results and a short guide to running the analysis again.'),
            ('validation', 1200, 96, 'Comment saurez-vous que le résultat vous convient ?', 'How will you know the result meets your needs?',
             'Ex. comparer le comptage automatique à un comptage manuel sur un petit lot indépendant, avec des images faciles et difficiles. Convenez ensemble de l’écart acceptable.',
             'E.g. compare automated and manual counts on a small independent set with easy and difficult images. Agree together on an acceptable difference.'),
            ('next_step', 1200, 84, 'Quelle première étape proposez-vous ?', 'What first step would you suggest?',
             'Ex. envoyer cinq images représentatives et leurs annotations, puis discuter ensemble des mesures et du format des résultats.',
             'E.g. send five representative images and their annotations, then discuss measurements and the output format.'),
        ),
    ),
)
FIELDS = tuple((key, limit) for *_, page_fields in PAGES for key, limit, *_ in page_fields)


def blank_form(language):
    from reportlab.lib.colors import HexColor, white
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfgen.canvas import Canvas

    stream = BytesIO()
    page = Canvas(stream, pagesize=A4)
    english = language == 'en'
    heading = 'Project request' if english else 'Demande de projet'
    page.setTitle('BIOME - ' + heading)
    page.setAuthor('BIOME')
    ink, accent, muted = map(HexColor, ('#172139', '#284daa', '#414e66'))
    left, width = 45, A4[0] - 90

    def line(value, y, size=10, *, font='Helvetica', color=ink, x=left):
        page.setFillColor(color)
        page.setFont(font, size)
        page.drawString(x, y, value)

    def guidance(value, y):
        for part in simpleSplit(value, 'Helvetica', 10, width):
            line(part, y, color=muted)
            y -= 13
        return y

    for number, (title_fr, title_en, intro_fr, intro_en, fields) in enumerate(PAGES, 1):
        line('BIOME  /  ' + heading, 799, 11, font='Helvetica-Bold', color=accent)
        line(title_en if english else title_fr, 766, 24, font='Helvetica-Bold')
        y = guidance(intro_en if english else intro_fr, 742)
        if number == 1:
            y = guidance(
                'Fill in the fields in a PDF reader, save the file and return the saved copy.'
                if english else 'Remplissez les champs dans un lecteur PDF, enregistrez le fichier et renvoyez la copie enregistrée.',
                y,
            )
        y -= 11
        for key, limit, height, label_fr, label_en, hint_fr, hint_en in fields:
            label = label_en if english else label_fr
            line(label, y, 10, font='Helvetica-Bold')
            y -= 14
            hint = hint_en if english else hint_fr
            if hint:
                y = guidance(hint, y)
            args = dict(
                name=f'{FIELD_PREFIX}_{language}_{key}', tooltip=label,
                x=left, y=y-height+4, width=width, height=height, maxlen=limit,
                fontName='Helvetica', fontSize=10, textColor=ink,
                fillColor=white, borderColor=HexColor('#9eaac0'), borderWidth=0.8,
            )
            if key == 'activity_type':
                choices = [(en if english else fr, code) for code, fr, en in ACTIVITIES]
                page.acroForm.choice(value='unspecified', options=choices, **args)
            else:
                page.acroForm.textfield(fieldFlags='multiline' if height > 26 else '', **args)
            y -= height + 11
        line('BIOME  /  ' + heading, 31, 9, color=muted)
        line(f'{number} / {len(PAGES)}', 31, 9, x=left+width-23, color=muted)
        page.showPage()
    page.save()
    return stream.getvalue()


def is_pdf_request(data):
    return isinstance(data, dict) and str(data.get('name', '')).lower().endswith('.pdf')


def form_fields(fields):
    for prefix, schema in ((FIELD_PREFIX, FIELDS), ('biome_request_v1', LEGACY_FIELDS)):
        for language in ('fr', 'en'):
            names = {key: f'{prefix}_{language}_{key}' for key, _ in schema}
            if all(name in fields and fields[name].get('/FT') == ('/Ch' if key == 'activity_type' else '/Tx')
                   for key, name in names.items()):
                return [(key, limit, fields[names[key]]) for key, limit in schema]
    raise ValueError('Utilisez le formulaire BIOME rempli et enregistré. Si le PDF a été imprimé ou aplati, demandez le fichier rempli d’origine.')


def read_form(data):
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError
    from pypdf.generic import TextStringObject

    invalid = 'Ce fichier PDF est illisible. Ouvrez-le dans un lecteur PDF et vérifiez qu’il est intact.'
    name = data['name']
    content = data.get('content')
    if not isinstance(name, str) or Path(name).name != name or '/' in name or '\\' in name:
        raise ValueError(invalid)
    if not isinstance(content, str) or len(content) > 4 * ((MAX_PDF_BYTES + 2) // 3):
        raise ValueError('Le formulaire PDF doit faire 5 Mo maximum.')
    try:
        raw = base64.b64decode(content, validate=True)
    except ValueError:
        raise ValueError(invalid) from None
    if len(raw) > MAX_PDF_BYTES:
        raise ValueError('Le formulaire PDF doit faire 5 Mo maximum.')
    if not raw.startswith(b'%PDF-'):
        raise ValueError(invalid)
    try:
        reader = PdfReader(BytesIO(raw))
        if reader.is_encrypted:
            raise ValueError('Le formulaire PDF est protégé. Demandez une copie enregistrée sans mot de passe.')
        fields = reader.get_fields() or {}
    except (PyPdfError, RecursionError, TypeError, KeyError, AttributeError, OSError, IndexError):
        raise ValueError(invalid) from None
    values = {}
    for key, limit, field in form_fields(fields):
        value = field.get('/V', '')
        if value != '' and not isinstance(value, TextStringObject):
            raise ValueError(invalid)
        value = value.replace('\r\n', '\n').replace('\r', '\n').strip()
        if len(value) > limit or ('\n' in value and key in ('contact', 'email', 'group', 'title')):
            raise ValueError('Une réponse dépasse la taille prévue ou contient des sauts de ligne inattendus. Corrigez le PDF puis réimportez-le.')
        if key == 'activity_type' and value:
            value = next((code for code, fr, en in ACTIVITIES if value in (code, fr, en)), '')
            if value == 'unspecified':
                value = ''
        if value:
            values[key] = value
    if not values:
        raise ValueError('Le formulaire BIOME est vide. Demandez au demandeur de le remplir et de l’enregistrer.')
    return {
        'kind': 'pdf',
        'participants': values.pop('participants', ''),
        'text': values.pop('request', ''),
        'suggestions': values,
        'source': {'name': name, 'content': content, 'role': 'attachment', 'caption': 'Formulaire de demande original'},
        'images': [],
    }
