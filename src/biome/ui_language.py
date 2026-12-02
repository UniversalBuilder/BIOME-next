"""Application interface labels. Project content is never passed to this renderer."""

import html
from html.parser import HTMLParser
import json
import re
from ui_english import GENERATED_ENGLISH

ENGLISH = {
    **GENERATED_ENGLISH,
    'Aller au contenu': 'Skip to content', 'Espaces BIOME': 'BIOME workspaces',
    'ESPACE DE TRAVAIL': 'WORKSPACE', 'Projets': 'Projects', 'Projet': 'Project',
    'Contacts': 'Contacts', 'Bilan': 'Report', 'Catalogue': 'Catalogue', 'Paramètres': 'Settings',
    'Quitter BIOME': 'Quit BIOME', 'Prototype local': 'Local preview', 'Application locale': 'Local application',
    'Apparence': 'Appearance', 'Thème': 'Theme', 'Langue de l’interface': 'Interface language',
    'À propos': 'About', 'Versions et notes de publication': 'Versions and release notes',
    'Tester la connexion locale': 'Test local connection', 'Modèle installé': 'Installed model',
    'Choisir un modèle': 'Choose a model', 'Ollama est accessible.': 'Ollama is reachable.',
    'Aucun modèle local installé.': 'No local model installed.', 'Connexion à Ollama…': 'Connecting to Ollama…',
    'Nouveau projet': 'New project', 'Commencer un projet': 'Start a project',
    'Retrouvez un projet et reprenez son cahier.': 'Find a project and open its notebook.',
    'Titre': 'Title', 'Contact': 'Contact', 'Groupe': 'Group', 'Groupe / laboratoire': 'Group / lab',
    'Demande initiale': 'Initial request', 'Projets du catalogue': 'Catalogue projects',
    'Tous les projets enregistrés': 'All saved projects', 'En cours': 'In progress',
    'Analyses et travaux actifs': 'Active analyses and work', 'En validation': 'In review',
    'Projets au statut de validation': 'Projects in review', 'À cadrer': 'To scope',
    'Terminé': 'Completed', 'En pause': 'On hold', 'Non renseigné': 'Not specified',
    'Non renseignée': 'Not specified', 'En préparation': 'In preparation', 'Tous': 'All',
    'Rechercher': 'Search', 'Statut': 'Status', 'Actualiser': 'Refresh',
    'Date du projet': 'Project date', 'Dernière activité': 'Last activity',
    'Projet, contact ou groupe…': 'Project, contact or group…', '← Projets': '← Projects',
    'Temps & bilan': 'Time & reporting', 'Hors bilan': 'Excluded from reporting',
    'Modifier les informations': 'Edit project information', 'Modifier le cadrage': 'Edit project scope',
    'Cadrer le projet': 'Define project scope', 'Supprimer le projet…': 'Delete project…',
    'Cadrage du projet': 'Project scope', 'Intervention principale': 'Primary activity',
    'Objectif convenu': 'Agreed objective', 'Livrable convenu': 'Agreed deliverable',
    'Prochaine étape': 'Next step', 'Définir une étape': 'Set next step', 'Modifier l’étape': 'Edit next step',
    'Aucune prochaine étape définie.': 'No next step defined.', 'Notes épinglées': 'Pinned notes',
    '+ Ajouter': '+ Add', 'Cahier': 'Notebook', 'Fichiers': 'Files', 'Livraisons': 'Deliveries',
    'Fichiers et données': 'Files and data', 'Entrées': 'Entries', 'Frise': 'Timeline',
    'Vue du cahier': 'Notebook view', 'Frise du projet': 'Project timeline',
    'Frise chronologique, défilement horizontal': 'Timeline, scroll horizontally',
    'Activer les résumés IA': 'Enable AI summaries', 'Actualiser les résumés': 'Refresh summaries',
    'Résumés à jour.': 'Summaries are up to date.', 'Traduction du cahier': 'Notebook translation',
    'Langue cible': 'Target language', 'Traduire le cahier': 'Translate notebook',
    'Traduction · Français': 'Translation · French', 'Traduction · English': 'Translation · English',
    'Langue du livrable': 'Delivery language', 'Ajouter une entrée': 'Add entry',
    'Importer un échange': 'Import correspondence', 'Nouvelle entrée': 'New entry',
    'Modifier une entrée': 'Edit entry', 'Note': 'Note', 'Type': 'Type',
    'Date de l’activité': 'Activity date', 'Heure de l’activité': 'Activity time',
    'Note de travail': 'Work note', 'Essai / run': 'Experiment / run', 'Réunion': 'Meeting',
    'Échange': 'Correspondence', 'Décision': 'Decision', 'Effacer': 'Clear',
    'Tous les tags': 'All tags', 'Texte, tag, fichier ou légende…': 'Text, tag, file or caption…',
    'Mise en forme de la note': 'Note formatting', 'Gras': 'Bold', 'Italique': 'Italic',
    'Liste à puces': 'Bulleted list', 'Liste numérotée': 'Numbered list', 'Code en ligne': 'Inline code',
    'Outils IA': 'AI tools', 'Actions IA': 'AI actions', 'Outils IA avec Ollama': 'AI tools with Ollama',
    'Résumer': 'Summarize', 'Reformuler': 'Rewrite', 'Traduire en français': 'Translate into French',
    'Traduire en anglais': 'Translate into English', 'Propositions IA': 'AI suggestions',
    'Rétablir le texte avant l’IA': 'Restore pre-AI text', 'Écris ta note…': 'Write your note…',
    'Temps et classement': 'Time and classification', 'Temps humain estimé': 'Estimated work time',
    'Heures': 'Hours', 'Minutes': 'Minutes', 'Fichiers de l’entrée': 'Entry files',
    'Joindre des fichiers': 'Attach files', 'Lier un fichier existant…': 'Link an existing file…',
    'Récapitulatif du temps enregistré': 'Recorded time summary', 'Rôle': 'Role',
    'Pièce jointe': 'Attachment', 'Libellé de version': 'Version label',
    'Séparés par des virgules': 'Comma-separated', 'Enregistrer le cadrage': 'Save project scope',
    'Enregistrer dans le dossier': 'Save entry', 'Enregistrer la correction': 'Save changes',
    'Enregistrer': 'Save', 'Annuler': 'Cancel', 'Fermer': 'Close', 'Ajouter': 'Add',
    'Modifier': 'Edit', 'Télécharger': 'Download', 'Retirer': 'Remove',
    'Contacts et groupes': 'Contacts and groups', 'Ajouter à l’annuaire': 'Add to directory',
    'Bilan d’activité': 'Activity report', 'Année': 'Year', 'Du': 'From', 'Au': 'To',
    'Exporter le bilan (ZIP)': 'Export report (ZIP)', 'Nouvelle livraison': 'New delivery',
    'Préparer une livraison': 'Prepare delivery', 'Livraisons enregistrées': 'Saved deliveries',
    'Données externes': 'External data', 'Aperçu indisponible.': 'Preview unavailable.',
    'Chargement…': 'Loading…', 'Opération impossible': 'Operation failed',
    'Informations indisponibles.': 'Information unavailable.', 'Thème enregistré.': 'Theme saved.',
    'Aide sur cet écran': 'Help for this screen', 'Fermer l’aide': 'Close help',
    'Langue enregistrée. Rechargez la page pour appliquer le choix.': 'Language saved. Reload the page to apply it.',
    'Recharger la page': 'Reload page',
    'La langue de l’interface est enregistrée pour cette installation.': 'The interface language is saved for this installation.',
    'Modifier le groupe': 'Edit group', 'Groupes': 'Groups', 'Actions': 'Actions',
    'Modifier ': 'Edit ', 'Supprimer ': 'Delete ', 'Réattribuer et supprimer': 'Reassign and delete',
    'Aucun catalogue ouvert': 'No catalogue open', 'Proposée': 'Suggested',
    'Objectif': 'Objective', 'Livrable': 'Deliverable', 'Motif': 'Reason',
    'Tableau': 'Table', 'Agrandir ': 'Enlarge ', 'Modifier les données liées': 'Edit linked data',
    'Utilisation': 'Use', 'Copie dans le projet': 'Copy in project', 'Copie sur stockage externe': 'Copy on external storage',
    'Commentaire': 'Comment', 'Dossier structuré du projet': 'Structured project folder',
    'Niveau': 'Severity', 'Constat': 'Finding', 'Erreur': 'Error', 'Restaurer': 'Restore',
    'Supprimer': 'Delete', 'Corriger une durée autonome': 'Edit standalone time',
    'Lié au cahier': 'Linked to notebook', 'Estimation historique': 'Historical estimate',
    'Déplier': 'Expand', 'Replier': 'Collapse', 'Fichiers à copier': 'Files to copy',
    'Dans la sélection': 'Selected', 'Retirer de la livraison': 'Remove from delivery',
}


def text(value, language):
    return ENGLISH.get(value, value) if language == 'en' else value


class InterfaceHTML(HTMLParser):
    attributes = {'placeholder', 'title', 'aria-label', 'data-tooltip', 'data-placeholder'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.parts = []
        self.pending = []
        self.skip = False

    def handle_starttag(self, tag, attrs):
        self.flush()
        self.skip = self.skip or tag in ('script', 'style')
        raw = self.get_starttag_text()
        if tag == 'html':
            raw = raw.replace('lang="fr"', 'lang="en"')
        for name, value in attrs:
            if name in self.attributes and value in ENGLISH:
                pattern = r'(\s' + name + r'\s*=\s*)(["\'])(.*?)\2'
                raw = re.sub(pattern, lambda m: m[1] + m[2] + html.escape(ENGLISH[value], quote=True) + m[2], raw, count=1)
        self.parts.append(raw)

    def handle_endtag(self, tag):
        self.flush()
        if tag in ('script', 'style'):
            self.skip = False
        self.parts.append('</' + tag + '>')

    def handle_data(self, value):
        self.pending.append(value)

    def flush(self):
        if not self.pending:
            return
        value = ''.join(self.pending)
        self.pending.clear()
        label = html.unescape(value.strip())
        if not self.skip and label in ENGLISH:
            leading = value[:len(value) - len(value.lstrip())]
            trailing = value[len(value.rstrip()):]
            value = leading + html.escape(ENGLISH[label]) + trailing
        self.parts.append(value)

    def handle_decl(self, value):
        self.flush()
        self.parts.append('<!' + value + '>')

    def handle_comment(self, value):
        self.flush()
        self.parts.append('<!--' + value + '-->')

    def handle_entityref(self, name):
        self.pending.append('&' + name + ';')

    def handle_charref(self, name):
        self.pending.append('&#' + name + ';')

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def render(page, language):
    dictionary = json.dumps(ENGLISH if language == 'en' else {}, ensure_ascii=False).replace('<', '\\u003c')
    position = page.index('<script')
    script = '<script>globalThis.biomeText = (labels => value => Object.hasOwn(labels, value) ? labels[value] : value)(' + dictionary + ');</script>'
    page = page[:position] + script + page[position:]
    if language == 'fr':
        return page
    parser = InterfaceHTML()
    parser.feed(page)
    parser.close()
    parser.flush()
    return ''.join(parser.parts)
