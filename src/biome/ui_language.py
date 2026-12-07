"""Application interface labels. Project content is never passed to this renderer."""

import html
from html.parser import HTMLParser
import json
import re
from ui_english import GENERATED_ENGLISH

ENGLISH = {
    **GENERATED_ENGLISH,
    'Importez le PDF rempli pour reprendre les réponses.': 'Import the completed PDF to reuse its answers.',
    'Vous pouvez choisir ce dossier plus tard depuis Fichiers.': 'You can choose this folder later from Files.',
    'Pour un nouvel utilisateur, renseignez aussi son groupe.': 'For a new user, enter their group as well.',
    'Dates du projet': 'Project dates',
    'En savoir plus': 'Learn more',
    'Sélectionnez les catégories qui concernent ce projet.': 'Select the categories that apply to this project.',
    'Le groupe principal s’applique aux prochains projets.': 'The primary group applies to future projects.',
    'Interface': 'Interface',
    'Notes de publication': 'Release notes',
    'Vue de l’annuaire': 'Directory view',
    'Catégories du cadrage': 'Project scope categories',
    'Appliquer la période': 'Apply period',
    'Les répartitions utilisent les valeurs renseignées. Un projet peut apparaître sur plusieurs périodes.': 'Breakdowns use recorded values. A project can appear in more than one period.',
    'Le tableau affiche le statut actuel de chaque projet.': 'The table shows the current status of each project.',
    'Temps renseigné': 'Recorded time',
    'Installer un catalogue de démonstration': 'Install a demo catalogue',
    'Vérifier les accès': 'Check access',
    'La sauvegarde contient le catalogue. Les données externes restent à leur emplacement.': 'The backup contains the catalogue. External data stays in its original location.',
    'Que contient l’import ?': 'What does the import include?',
    'Le message peut être conservé en pièce jointe (50 Mo maximum). BIOME peut extraire les illustrations intégrées d’un fichier .msg. Pour un fichier .eml, les pièces jointes restent dans le message source.': 'The message can be saved as an attachment (up to 50 MB). BIOME can extract embedded images from .msg files. For .eml files, attachments stay in the original message.',
    'Ou coller le texte': 'Or paste the text',
    'Comment cette durée est-elle comptée ?': 'How is this time counted?',
    'Que change l’exclusion ?': 'What does exclusion change?',
    'Le projet est écarté des bilans de toutes les périodes. Ses heures restent consultables ici.': 'The project is excluded from reports for all periods. Its recorded time is still available here.',
    'Langue de la livraison': 'Delivery language',
    'Fermer la préparation': 'Close preparation',
    'Choisir les éléments à transmettre': 'Choose items to deliver',
    'Sélection': 'Selection',
    'Vérification': 'Review',
    'Que contient le ZIP ?': 'What is in the ZIP?',
    'Le ZIP contient un compte rendu du projet et les éléments sélectionnés.': 'The ZIP contains a project summary and the selected items.',
    'Démo': 'Demo',
    'Données fictives. Pour changer de catalogue, ouvrez Catalogue puis Catalogues récents.': 'Fictional data. To switch catalogues, open Catalogue, then Recent catalogues.',
    'Filtrer les projets par statut': 'Filter projects by status',
    'Gérer le projet': 'Manage project',
    'Le périmètre du projet reste à préciser.': 'The project scope is still to be agreed.',
    'Précisez ce qu’il faut préparer.': 'Specify what to prepare.',
    'Consignez l’action à reprendre.': 'Record where to pick up next.',
    'Les résultats sont à vérifier.': 'The results are ready for review.',
    'Retrouvez les versions transmises.': 'Find the versions you shared.',
    'Précisez ce qui permettra de reprendre.': 'Specify what is needed to resume.',
    'Voir les livraisons': 'View deliveries',
    'Dans le catalogue BIOME': 'In the BIOME catalogue',
    'Sur votre disque ou réseau': 'On your disk or network',
    'Créer un dossier…': 'Create a folder…',
    'Lier un dossier existant…': 'Link an existing folder…',
    'Données reçues et autres liens': 'Received data and other links',
    'Ajouter un lien…': 'Add a link…',
    'Créer un dossier de données': 'Create a data folder',
    'Chemin du dossier parent': 'Parent folder path',
    'Parcourir…': 'Browse…',
    'Nom du nouveau dossier': 'New folder name',
    'Recomposer le nom': 'Rebuild the name',
    'Préfixe': 'Prefix',
    'Titre court': 'Short title',
    'Identifiant': 'Identifier',
    'Appliquer au nom': 'Apply to folder name',
    'Chemin final': 'Final path',
    'Quels sous-dossiers seront créés ?': 'Which subfolders will be created?',
    'Organisation du dossier': 'Folder layout',
    'Vous pourrez déposer les fichiers vous-même ou utiliser la réception de BIOME.': 'You can add files yourself or use BIOME’s receiving workflow.',
    'Créer et lier le dossier': 'Create and link folder',
    'Copier le chemin': 'Copy path',
    'Chemin copié.': 'Path copied.',
    'Chemin sélectionné. Utilisez Ctrl+C pour le copier.': 'Path selected. Press Ctrl+C to copy it.',
    'Accès non vérifié': 'Access unchecked',
    'Vérifier l’accès': 'Check access',
    'Vérification en cours…': 'Checking access…',
    'Accessible': 'Accessible',
    'Introuvable': 'Not found',
    'Accès refusé': 'Access denied',
    'Délai dépassé': 'Timed out',
    'Inaccessible': 'Unavailable',
    'Vérification indisponible': 'Check unavailable',
    'Aucun autre emplacement ajouté.': 'No other locations added.',
    ' fichiers · ': ' files · ',
    'Ouvrir l’emplacement de ': 'Open location for ',
    'Aucun dossier d’images originales lié.': 'No folder for original images linked.',
    'Ouvrir le dossier': 'Open folder',
    'Ouvrir 01_raw': 'Open 01_raw',
    'Création du dossier…': 'Creating folder…',
    'Dossier créé et lié.': 'Folder created and linked.',
    'Aucune pièce jointe.': 'No attachments.',
    'Cadrage proposé dans le PDF': 'Proposed scope from the PDF',
    'Relisez ces réponses avant de créer le projet. Vous pourrez les préciser avec le demandeur dans le cadrage.': 'Review these answers before creating the project. You can refine them with the requester in the project scope.',
    'Question, mesures et données': 'Question, measurements and data',
    'Mesures et données (facultatif)': 'Measurements and data (optional)',
    'Mesures et unités': 'Measurements and units',
    'Types de données, quantité et répartition': 'Data types, quantity and organization',
    'Formats et métadonnées': 'Formats and metadata',
    'Qualité et limites des données': 'Data quality and limitations',
    'Type d’aide, résultat et validation': 'Type of help, output and validation',
    'Séparez les valeurs par des virgules.': 'Separate entries with commas.',
    'Ex. nombre de noyaux par image, puis moyenne par échantillon.': 'E.g. nuclei count per image, then mean count per sample.',
    'Ex. 60 images, deux conditions, 3 échantillons par condition.': 'E.g. 60 images, two conditions, 3 samples per condition.',
    'Ex. OME-TIFF 16 bits, taille de pixel, tableau reliant les fichiers aux échantillons.': 'E.g. 16-bit OME-TIFF, pixel size, mapping of files to samples.',
    'Ex. images floues, signal variable, exemples déjà annotés.': 'E.g. blurred images, variable signal, existing annotated examples.',
    "Partir d’un formulaire PDF": "Start from a PDF form",
    "Envoyez le PDF vierge au demandeur. À son retour, importez le fichier rempli pour préremplir le projet. Pour partir de zéro, remplissez directement les champs ci-dessous.": "Send the blank PDF to the requester. Import the completed file when it comes back to fill in the project. To start from scratch, fill in the fields below.",
    "Formulaire vierge (FR)": "Blank form (FR)",
    "Formulaire vierge (EN)": "Blank form (EN)",
    "Formulaire rempli (PDF)": "Completed form (PDF)",
    "Préremplir le projet": "Fill in project from PDF",
    "Importer une demande depuis un e-mail ou du texte": "Import a request from email or text",
    "Retirer le fichier source": "Remove source file",
    "Objectif et résultat attendu": "Goal and expected output",
    "Résultat attendu": "Expected output",
    "Fichier source retiré. Les réponses préremplies restent modifiables.": "Source file removed. The imported answers can still be edited.",
    "Retirez le fichier source avant d’importer une autre demande.": "Remove the source file before importing another request.",
    "Choisissez le formulaire PDF rempli.": "Choose the completed PDF form.",
    "Le formulaire PDF doit faire 5 Mo maximum.": "The PDF form must be 5 MB or smaller.",
    "PDF lu. Complétez les champs obligatoires avant de créer le projet.": "PDF read. Complete the required fields before creating the project.",
    "PDF lu. Vérifiez les réponses et les utilisateurs avant de créer le projet.": "PDF read. Review the answers and users before creating the project.",
    "Collaborateurs à vérifier dans l’annuaire": "Collaborators to check in the directory",
    "Réponses reconnues. Vérifiez les champs proposés. Le fichier source sera conservé dans le cahier.": "Answers recognized. Review the suggested fields. The source file will be kept in the notebook.",
    "Aucun libellé reconnu. Saisissez les informations du projet. Le fichier source sera conservé dans le cahier.": "No labels recognized. Enter the project details. The source file will be kept in the notebook.",
    "Choisissez où créer le dossier des gros fichiers. Vous pouvez aussi le faire plus tard depuis Fichiers.": "Choose where to create the folder for large files. You can also do this later from Files.",
    "Ce fichier PDF est illisible. Ouvrez-le dans un lecteur PDF et vérifiez qu’il est intact.": "This PDF could not be read. Open it in a PDF reader and check that the file is intact.",
    "Le formulaire PDF est protégé. Demandez une copie enregistrée sans mot de passe.": "The PDF form is password-protected. Ask for a copy saved without a password.",
    "Utilisez le formulaire BIOME rempli et enregistré. Si le PDF a été imprimé ou aplati, demandez le fichier rempli d’origine.": "Use the completed BIOME form. If it was printed or flattened, ask for the original completed file.",
    "Une réponse dépasse la taille prévue ou contient des sauts de ligne inattendus. Corrigez le PDF puis réimportez-le.": "An answer is too long or contains unexpected line breaks. Correct the PDF and import it again.",
    "Le formulaire BIOME est vide. Demandez au demandeur de le remplir et de l’enregistrer.": "The BIOME form is empty. Ask the requester to complete and save it.",
    'Rechercher dans l’annuaire…': 'Search the directory…',
    'Rechercher dans l’annuaire': 'Search the directory',
    'Aucune fiche dans cette liste.': 'No records in this list.',
    'Actions du projet': 'Project actions',
    'Objectif et livrable': 'Goal and expected delivery',
    'Repères du projet': 'Project notes and next step',
    'Rechercher dans le cahier…': 'Search the notebook…',
    'Démo avec des données fictives · Retour via Catalogue → Catalogues récents.': 'Demo with fictional data · Return via Catalogue → Recent catalogues.',
    "Choisir un utilisateur…": "Choose a user…",
    "Utilisateur": "User",
    "Utilisateurs impliqués": "Involved users",
    "Utilisateurs et groupes": "Users and groups",
    "Utilisateurs": "Users",
    "Utilisateur principal": "Primary user",
    "Projet, utilisateur ou groupe…": "Project, user or group…",
    "Ajouter un utilisateur": "Add a user",
    "Ajouter ou déplacer un utilisateur": "Add or move a user",
    "Cliquez sur un nom pour modifier sa fiche. Attribuez un groupe principal à un utilisateur, ou ajoutez un membre depuis la fiche d’un groupe.": "Click a name to edit its record. Assign a primary group to a user, or add a member from a group’s record.",
    "Le projet démarre au statut « À cadrer ». Si vous saisissez un nouvel utilisateur, indiquez aussi son groupe.": "The project starts with the To scope status. If you enter a new user, also enter their group.",
    "Pour cet exercice, sélectionnez le groupe proposé pour l’utilisateur fictif.": "For this exercise, select the suggested group for the fictional user.",
    "Gérer les utilisateurs, les groupes et les catégories proposés dans les projets.": "Manage users, groups, and categories offered in projects.",
    "Ouvrir le formulaire de création : titre, utilisateur et demande initiale.": "Open creation form: title, user, and initial request.",
    "Enregistrer l’utilisateur ou le groupe saisi dans l’annuaire.": "Save the user or group entered in the directory.",
    "Corriger le titre, l’utilisateur, le groupe ou les dates du projet.": "Correct the title, user, group, or project dates.",
    "Renseignez un titre, un utilisateur et la demande. Le projet sera créé « À cadrer », puis ouvert dans le cahier.": "Enter a title, user, and request. The project will be created as \"To be scoped,\" then opened in the notebook.",
    "Cherchez dans le titre, l’utilisateur ou le groupe, puis combinez avec un statut. Effacez la recherche pour élargir les résultats.": "Search by title, user, or group, then combine with a status. Clear search to broaden results.",
    "Trois informations suffisent pour commencer : titre, utilisateur et demande initiale. Le cadrage pourra être complété ensuite.": "Three pieces of information are enough to start: title, user, and initial request. Scoping can be completed later.",
    "Titre et utilisateur": "Title and user",
    "Les utilisateurs et groupes sont proposés lors de la création et de la correction des projets. Ce ne sont pas des comptes d’accès à BIOME.": "Users and groups are suggested during project creation and correction. These are not BIOME access accounts.",
    "Crée ou corrige une fiche de utilisateur ou de groupe. Les corrections sont historisées.": "Creates or corrects a user or group card. Corrections are logged.",
    "Créer un utilisateur et le rattacher": "Create a user and assign their group",
    "Ajoutez un utilisateur fictif et sélectionnez « {group} » dans le menu « Groupe principal ».": "Add a fictional user and select “{group}” from the Primary group menu.",
    "Après avoir enregistré l’utilisateur, retrouvez son nom dans la colonne « Membres » du tableau des groupes.": "After saving the user, look for their name in the Members column of the Groups table.",
    "Vérifier le groupe du projet": "Check the project’s group",
    "Ouvrez « Nouveau projet ». L’utilisateur « {contact} » est déjà renseigné pour l’exercice. BIOME reprend automatiquement son groupe principal.": "Open New project. The exercise fills in the user “{contact}”. BIOME automatically uses their primary group.",
    "Vérifiez que le groupe « {group} » s’affiche, puis cliquez sur « Créer le projet d’essai ».": "Check that the group “{group}” is displayed, then click “Create practice project”.",
    "Modifier l’utilisateur": "Edit user",
    "Afficher les utilisateurs": "Show users",
    "Autres utilisateurs du projet": "Other project users",
    "Utilisateur à vérifier": "User to review",
    "Retirer du projet": "Remove from project",
    "Un participant est introuvable dans l’annuaire.": "A participant could not be found in the directory.",
    "Renseignez le groupe principal de cet utilisateur dans l’annuaire.": "Set this user’s primary group in the directory.",
    "Ce projet conserve son groupe enregistré. Choisissez à nouveau l’utilisateur pour reprendre son groupe principal.": "This project keeps its saved group. Select the user again to use their primary group.",
    "Le groupe reprend celui de l’utilisateur principal dans l’annuaire.": "The group follows the primary user’s directory affiliation.",
    "Pour cet exercice, choisissez à nouveau l’utilisateur fictif pour reprendre son groupe.": "For this exercise, select the fictional user again to use their group.",
    'Afficher les contacts': 'Show contacts',
    'Afficher les groupes': 'Show groups',
    'Rechercher dans la liste…': 'Search the list…',
    'Aucun résultat.': 'No results.',
    "Ajouter ou déplacer un contact": "Add or move a contact",
    "Choisir un groupe…": "Choose a group…",
    "Créez d’abord un groupe": "Create a group first",
    "Choisir un contact…": "Choose a contact…",
    "Groupes à vérifier parmi les anciens rattachements ou projets": "Groups to review from earlier memberships or projects",
    "Groupe à vérifier": "Group to review",
    "Choisissez un contact et un groupe existants.": "Choose an existing contact and group.",
    "Choisissez un groupe pour créer ce nouveau contact.": "Choose a group to create this new contact.",
    "Le projet démarre au statut « À cadrer ». Si vous saisissez un nouveau contact, indiquez aussi son groupe.": "The project starts with the To scope status. If you enter a new contact, also enter their group.",
    "Créer un groupe": "Create a group",
    "Un groupe peut être un laboratoire, un service ou une équipe. Commencez par créer un groupe fictif pour apprendre où retrouver ses membres.": "A group can be a lab, a department or a team. Start by creating a fictional group so you can see where its members are listed.",
    "Cliquez sur « Ajouter un groupe », puis enregistrez le nom proposé ou saisissez votre propre exemple.": "Click “Add a group”, then save the suggested name or enter your own example.",
    "Créer un contact et le rattacher": "Add a contact to the group",
    "Ajoutez un contact fictif et sélectionnez « {group} » dans le menu « Groupe principal ».": "Add a fictional contact and choose “{group}” from the Primary group menu.",
    "Après avoir enregistré le contact, retrouvez son nom dans la colonne « Membres » du tableau des groupes.": "After saving the contact, look for their name in the Members column of the Groups table.",
    "Choisir le groupe d’un nouveau projet": "Choose a group for a new project",
    "Ouvrez « Nouveau projet ». Le contact « {contact} » est déjà renseigné pour l’exercice. BIOME propose son groupe principal sous les champs de contact.": "Open New project. The exercise fills in “{contact}” for you. BIOME suggests their primary group below the contact fields.",
    "Cliquez sur « {group} » dans les suggestions, puis sur « Créer le projet d’essai ». Le groupe choisi sera enregistré sur ce projet.": "Click “{group}” in the suggestions, then click “Create practice project”. The group you choose is saved with the project.",
    "Ajouter un groupe": "Add a group",
    "Ajouter un contact": "Add a contact",
    "Labo Démo": "Demo Lab",
    "Camille Démo": "Camille Demo",
    "Projet d’essai": "Practice project",
    "Créer le projet d’essai": "Create practice project",
    "Pouvez-vous m’aider à annoter une image d’exemple ?": "Could you help me annotate a sample image?",
    "Le groupe « {group} » est enregistré. Vous pouvez maintenant lui ajouter un membre.": "The group “{group}” is saved. You can now add a member.",
    "« {contact} » apparaît maintenant dans la colonne « Membres » de « {group} ».": "“{contact}” now appears in the Members column for “{group}”.",
    "Votre projet d’essai a été créé avec le groupe « {group} ».": "Your practice project was created with the group “{group}”.",
    "La suite se déroule dans un projet déjà préparé avec une image d’exemple à retrouver et à partager.": "You’ll continue in a prepared project with a sample image to find and share.",
    "Pour cet exercice, choisissez le groupe créé à l’étape précédente.": "For this exercise, choose the group you created in the previous step.",
    "Pour cet exercice, sélectionnez le groupe proposé pour le contact fictif.": "For this exercise, select the suggested group for the fictional contact.",
    "Groupe principal": "Primary group",
    "Rechercher un groupe": "Find a group",
    "Membres": "Members",
    "Aucun membre rattaché": "No members yet",
    "Aucun groupe rattaché": "No groups assigned",
    "Ajoutez d’abord un groupe pour pouvoir y rattacher des contacts.": "Add a group first so you can assign contacts to it.",
    "Groupe principal du contact. Vous pouvez choisir un autre groupe pour ce projet.": "Contact’s primary group. You can choose a different group for this project.",
    "Choisir ce groupe pour le projet.": "Use this group for the project.",
    "Cliquez sur un nom pour modifier sa fiche. Attribuez un groupe principal à un contact, ou ajoutez un membre depuis la fiche d’un groupe.": "Click a name to edit its record. Assign a primary group to a contact, or add a member from a group’s record.",
    "Un changement de groupe principal sert aux prochains projets. Les projets existants gardent leur groupe. Si vous renommez une fiche, les projets liés reprennent le nouveau nom.": "A primary group change is used for future projects. Existing projects keep their group. If you rename a record, linked projects use the new name.",
    "Les membres de ce groupe seront rattachés au groupe de remplacement.": "Members of this group will move to the replacement group.",
    "Les membres resteront dans l’annuaire et leur lien avec ce groupe sera retiré.": "Members will stay in the directory. Their link to this group will be removed.",
    "Le groupe principal sera proposé à la fiche de remplacement si elle n’a pas encore de groupe.": "The replacement can inherit this primary group if it has no group.",
    "Le rattachement de ce contact à son groupe sera retiré.": "This contact’s link to the group will be removed.",
    "Choisissez un groupe existant pour ce contact.": "Choose an existing group for this contact.",
    "Le groupe de ce contact a changé. Rouvrez sa fiche.": "This contact’s group has changed. Reopen their record.",
    'Bienvenue dans BIOME': 'Welcome to BIOME',
    "Définir le travail à faire": "Decide what to do",
    "Dans BIOME, le « cadrage » répond à trois questions. Que faut-il faire ? Qu’allez-vous remettre ? Quelle est la prochaine action ?": "In BIOME, the project scope answers three questions. What needs doing? What will you hand over? What is the next action?",
    "Par exemple, pour aider Alex à analyser des images, vous pouvez promettre une image annotée et prévoir de tester la méthode sur un premier exemple.": "For example, to help Alex analyse some images, you could agree to send back an annotated image and plan to test the method on one sample first.",
    "Noter ce que vous avez fait": "Record what you did",
    "Le cahier est le journal du projet. Il garde la date de vos essais, échanges et décisions. Pour essayer, écrivez « J’ai testé la méthode sur une image » et enregistrez la note.": "The notebook is your project journal. It keeps a dated record of tests, conversations and decisions. Try writing “I tested the method on one image” and save the entry.",
    "Vous pouvez aussi indiquer le temps passé, par exemple 15 minutes, et ajouter une image pour illustrer la note.": "You can also enter how long you spent, such as 15 minutes, and add an image to illustrate the entry.",
    "Retrouver une note par date": "Find an entry by date",
    "L’onglet « Frise » présente les notes dans l’ordre où les événements se sont produits. Faites défiler la ligne de gauche à droite, puis cliquez sur une carte datée pour ouvrir la note complète.": "The Timeline tab shows entries in the order events happened. Scroll along the line from left to right, then click a dated card to open the full entry.",
    "Essayez avec la note que vous venez d’écrire. Chaque carte montre un extrait de la note si Ollama est désactivé.": "Try it with the entry you just wrote. Each card shows a short excerpt if Ollama is turned off.",
    "Retrouver les fichiers du projet": "Find project files",
    "Ouvrez « Fichiers » pour retrouver les documents ajoutés dans le cahier, comme l’image d’exemple, et les fichiers ou dossiers que vous avez liés.": "Open Files to find documents added to notebook entries, such as the sample image, and any files or folders you have linked.",
    "Si un gros fichier est déjà dans votre dossier de travail, liez-le à BIOME. Vous pourrez le retrouver ici en gardant une seule copie sur le disque.": "If a large file is already in your working folder, link it in BIOME. You can find it here while keeping a single copy on disk.",
    "Choisir quoi envoyer": "Choose what to send",
    "Dans « Livraisons », cochez ce que votre destinataire doit recevoir : une ou plusieurs notes, des images, des documents ou des scripts. Cochez votre note, puis utilisez la recherche pour trouver et cocher synthetic-cells.png.": "In Deliveries, tick what your recipient needs: one or more entries, images, documents or scripts. Tick your entry, then use the search box to find and tick synthetic-cells.png.",
    "Cliquez sur « Vérifier la livraison », puis sur « Créer le ZIP ». Le ZIP rassemble votre sélection dans un seul fichier à partager.": "Click “Review delivery”, then “Create ZIP”. The ZIP bundles your selection into one file you can share.",
    "Voir combien de temps vous avez passé": "See how much time you spent",
    "Dans « Bilan », choisissez une année ou une plage de dates pour voir le total des heures enregistrées et leur répartition par projet.": "In Report, choose a year or a date range to see your recorded hours and how they break down by project.",
    "Dans un projet, « Temps & bilan » permet par exemple d’ajouter 30 minutes de préparation sans écrire de note. Pour un essai interne, cochez « Exclure ce projet de tous les bilans » pour que ses heures restent dans le projet et ne gonflent pas les totaux de votre activité.": "In a project, Time & reporting lets you add, for example, 30 minutes of prep without writing an entry. For an internal test, select “Exclude this project from all reports” to keep its hours in the project and out of your activity totals.",
    "Passer à vos propres projets": "Move on to your own projects",
    "Un catalogue est le dossier où BIOME enregistre vos projets, vos notes et les fichiers que vous avez préparés pour les partager. La démo utilise son propre dossier.": "A catalogue is the folder where BIOME stores your projects, notes and the files you have bundled to share. The demo uses its own folder.",
    "Pour démarrer, cliquez sur « Créer un catalogue… », puis sur « Nouveau projet » dans Projets. Si vous avez déjà un catalogue, ouvrez « Catalogues récents » pour le retrouver.": "To get started, click “Create a catalogue…”, then “New project” in Projects. If you already have a catalogue, find it under Recent catalogues.",
    "Télécharger le ZIP": "Download the ZIP",
    "Ouvrez le ZIP téléchargé et extrayez son contenu. Le fichier README.html s’ouvre dans votre navigateur et présente les éléments que vous avez choisis.": "Open the downloaded ZIP and extract its contents. Open README.html in your browser to see what you selected.",
    "Envoyez le ZIP entier pour que votre destinataire ait aussi les fichiers.": "Share the entire ZIP so the recipient gets the files as well.",
    "Créez un groupe, un contact et un projet fictifs. Ensuite, écrivez une note et choisissez des fichiers à réunir dans un ZIP à partager.": "Create a fictional group, contact and project. Then write an entry and choose files to bundle into a ZIP you can share.",
    "Vous avez déjà un dossier de projets BIOME ? Vous pouvez l’ouvrir ci-dessous.": "Already have a BIOME project folder? Open it below.",
    "Voir l’objectif et la prochaine action": "View the goal and next action",
    "Essayer la démo guidée": "Try the guided demo",
    "Ouverture de la démo…": "Opening the demo…",
    "Reprendre la démo guidée": "Resume the guided demo",
    "Écrire ma note": "Write my note",
    "Le projet de démonstration est introuvable.": "The example project could not be found.",
    "Prise en main": "Getting started",
    "Refaites le parcours dans le catalogue de démonstration. Retrouvez ensuite votre catalogue dans « Catalogues récents ».": "Replay the tour in the demo catalogue. You can then find your own catalogue under Recent catalogues.",
    "Rejouer la démo guidée": "Replay the guided demo",
    "Mettre en pause": "Pause tour",
    "Démo guidée · Étape {step} sur {total}": "Guided demo · Step {step} of {total}",
    "Étape suivante": "Next step",
    "Terminer le parcours": "Finish the tour",
    'Vérifier la livraison': 'Review delivery',
    'Créer le ZIP': 'Create ZIP',
    'Catalogues récents': 'Recent catalogues',
    'Créer un catalogue…': 'Create a catalogue…',
    'Temps sans note': 'Time without a notebook entry',
    'Par exemple, ajoutez 30 minutes de préparation pour une date donnée. BIOME les ajoute aux heures déjà notées dans le cahier.': 'For example, add 30 minutes of prep for a specific date. BIOME adds it to the time already recorded in the notebook.',
    'Ajouter du temps sans note et choisir si les heures du projet comptent dans les bilans.': 'Add time without a notebook entry and choose whether project hours count in reports.',
    'Ajouter du temps à une date donnée, sans créer de note.': 'Add time for a specific date without writing a notebook entry.',
    'Exclure ce projet de tous les bilans': 'Exclude this project from all reports',
    'Enregistrer ce choix': 'Save choice',
    'Enregistrer si le projet compte dans les bilans.': 'Save whether the project counts in reports.',
    'Aller au contenu': 'Skip to content', 'Espaces BIOME': 'BIOME workspaces',
    'ESPACE DE TRAVAIL': 'WORKSPACE', 'Projets': 'Projects', 'Projet': 'Project',
    'Contacts': 'Contacts', 'Bilan': 'Report', 'Catalogue': 'Catalogue', 'Paramètres': 'Settings',
    'Prototype local': 'Local preview', 'Application locale': 'Local application',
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
