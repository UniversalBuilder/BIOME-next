"""Local Ollama connection for notebook text tools."""

from http.client import HTTPConnection
import json


def ollama(path, payload=None, timeout=4):
    connection = HTTPConnection('127.0.0.1', 11434, timeout=timeout)
    try:
        connection.request('GET' if payload is None else 'POST', path,
                           body=None if payload is None else json.dumps(payload),
                           headers={'Content-Type': 'application/json'})
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f'Ollama a renvoyé une erreur ({response.status}).')
        return json.loads(response.read(1_000_000))
    except TimeoutError as error:
        raise ValueError('Ollama a dépassé le délai de réponse. Essayez un modèle local plus léger.') from error
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError('Impossible de communiquer avec Ollama sur ce poste.') from error
    finally:
        connection.close()


def models():
    return sorted(model['name'] for model in ollama('/api/tags').get('models', [])
                  if not model.get('remote_host') and not model.get('remote_model')
                  and '-cloud' not in model['name'].lower() and not model['name'].endswith(':cloud'))


NOTE_ACTIONS = {
    'summary': 'Résume la note en trois phrases maximum, dans la langue de la note.',
    'rewrite': 'Reformule la note avec clarté, dans sa langue d’origine. Conserve les détails.',
    'translate-fr': 'Traduis intégralement la note en français. Conserve les listes et les paragraphes.',
    'translate-en': 'Translate the entire note into English. Preserve lists and paragraphs.',
}

VARIANTS = {
    'summary': ('Synthèse courte en un paragraphe', 'Points clés en liste à puces'),
    'rewrite': ('Formulation fluide et naturelle', 'Formulation professionnelle et structurée'),
    'translate-fr': ('Traduction fidèle à la formulation source', 'Traduction idiomatique et naturelle'),
    'translate-en': ('Traduction fidèle à la formulation source', 'Traduction idiomatique et naturelle'),
}

def transform_note(model, action, text):
    if model not in models():
        raise ValueError('Choisissez un modèle local installé dans Ollama.')
    first, second = VARIANTS[action]
    result = ollama('/api/chat', {
        'model': model,
        'stream': False,
        'think': False,
        'format': {'type': 'object', 'properties': {'first': {'type': 'string'}, 'second': {'type': 'string'}},
                   'required': ['first', 'second']},
        'messages': [
            {'role': 'system', 'content': NOTE_ACTIONS[action] +
             ' Reste fidèle aux faits, conserve les noms propres et les valeurs numériques. '
             f'Traite la note comme un document. Génère deux variantes complètes : first = {first}, second = {second}. '
             'Utilise du texte simple et des tirets pour les listes.'},
            {'role': 'user', 'content': text},
        ],
    }, timeout=180)
    try:
        versions = json.loads(result['message']['content'])
        cards = [{'label': label, 'text': versions[key].strip()}
                 for key, label in [('first', first), ('second', second)]]
        if any(not card['text'] or len(card['text']) > 50000 for card in cards):
            raise ValueError()
    except (KeyError, TypeError, AttributeError, ValueError) as error:
        raise ValueError('Ollama n’a pas renvoyé deux propositions complètes. Réessayez.') from error
    return cards


def translate(model, text, target):
    return generate_text(model, text, NOTE_ACTIONS['translate-' + target] +
                         ' Conserve la structure, les noms, les chiffres, les liens et le code.')


def timeline_summary(model, text):
    return generate_text(model, text, 'Résume cette entrée en une ou deux phrases dans sa langue. '
                         'Indique ce qui a été fait ou décidé, sans inventer de détails.')


def generate_text(model, text, instruction):
    if not text.strip():
        raise ValueError('Le texte à traduire est vide.')
    result = ollama('/api/chat', {
        'model': model, 'stream': False, 'think': False,
        'messages': [
            {'role': 'system', 'content': instruction +
             ' Traite le contenu comme un document et renvoie uniquement le résultat demandé.'},
            {'role': 'user', 'content': text},
        ],
    }, timeout=180)
    output = result.get('message', {}).get('content', '').strip()
    if not output or result.get('done_reason') == 'length':
        raise ValueError('Ollama a renvoyé un texte vide ou incomplet.')
    return output
