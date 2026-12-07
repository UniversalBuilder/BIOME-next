const themePicker = q('#settings-theme');

const projectContext = q('#project-context');
const wideProject = matchMedia('(min-width: 1100px)');
projectContext.open = wideProject.matches;
wideProject.addEventListener('change', event => { projectContext.open = event.matches; });

for (const popup of [q('#project-actions'), q('#notebook-filters')]) {
  document.addEventListener('pointerdown', event => {
    if (!popup.contains(event.target)) popup.open = false;
  });
  popup.addEventListener('keydown', event => {
    if (event.key !== 'Escape' || !popup.open) return;
    event.preventDefault();
    popup.open = false;
    popup.querySelector('summary').focus();
  });
}
q('#project-actions').addEventListener('click', event => {
  if (!event.target.closest('button')) return;
  q('#project-actions').open = false;
  if (!q('#delete-project-dialog').open) q('#project-actions > summary').focus();
});
q('#delete-project-dialog').addEventListener('close', () => {
  if (!q('#project-workspace').hidden) q('#project-actions > summary').focus();
});

const demoPanel = q('#demo-lesson');
const demoAction = q('#demo-lesson-action');
const demoNext = q('#demo-lesson-next');
const demoDownload = q('#demo-lesson-download');
const demoSteps = [
  ["group",
    "Créer un groupe",
    "Un groupe peut être un laboratoire, un service ou une équipe. Commencez par créer un groupe fictif pour apprendre où retrouver ses membres.",
    "Cliquez sur « Ajouter un groupe », puis enregistrez le nom proposé ou saisissez votre propre exemple."],
  ["contact",
    "Créer un utilisateur et le rattacher",
    "Ajoutez un utilisateur fictif et sélectionnez « {group} » dans le menu « Groupe principal ».",
    "Après avoir enregistré l’utilisateur, retrouvez son nom dans la colonne « Membres » du tableau des groupes."],
  ["project",
    "Vérifier le groupe du projet",
    "Ouvrez « Nouveau projet ». L’utilisateur « {contact} » est déjà renseigné pour l’exercice. BIOME reprend automatiquement son groupe principal.",
    "Vérifiez que le groupe « {group} » s’affiche, puis cliquez sur « Créer le projet d’essai »."],
  ["scope", "Définir le travail à faire",
    "Dans BIOME, le « cadrage » répond à trois questions. Que faut-il faire ? Qu’allez-vous remettre ? Quelle est la prochaine action ?",
    "Par exemple, pour aider Alex à analyser des images, vous pouvez promettre une image annotée et prévoir de tester la méthode sur un premier exemple."],
  ["note", "Noter ce que vous avez fait",
    "Le cahier est le journal du projet. Il garde la date de vos essais, échanges et décisions. Pour essayer, écrivez « J’ai testé la méthode sur une image » et enregistrez la note.",
    "Vous pouvez aussi indiquer le temps passé, par exemple 15 minutes, et ajouter une image pour illustrer la note."],
  ["timeline", "Retrouver une note par date",
    "L’onglet « Frise » présente les notes dans l’ordre où les événements se sont produits. Faites défiler la ligne de gauche à droite, puis cliquez sur une carte datée pour ouvrir la note complète.",
    "Essayez avec la note que vous venez d’écrire. Chaque carte montre un extrait de la note si Ollama est désactivé."],
  ["files", "Retrouver les fichiers du projet",
    "Ouvrez « Fichiers » pour retrouver les documents ajoutés dans le cahier, comme l’image d’exemple, et les fichiers ou dossiers que vous avez liés.",
    "Si un gros fichier est déjà dans votre dossier de travail, liez-le à BIOME. Vous pourrez le retrouver ici en gardant une seule copie sur le disque."],
  ["delivery", "Choisir quoi envoyer",
    "Dans « Livraisons », cochez ce que votre destinataire doit recevoir : une ou plusieurs notes, des images, des documents ou des scripts. Cochez votre note, puis utilisez la recherche pour trouver et cocher synthetic-cells.png.",
    "Cliquez sur « Vérifier la livraison », puis sur « Créer le ZIP ». Le ZIP rassemble votre sélection dans un seul fichier à partager."],
  ["report", "Voir combien de temps vous avez passé",
    "Dans « Bilan », choisissez une année ou une plage de dates pour voir le total des heures enregistrées et leur répartition par projet.",
    "Dans un projet, « Temps & bilan » permet par exemple d’ajouter 30 minutes de préparation sans écrire de note. Pour un essai interne, cochez « Exclure ce projet de tous les bilans » pour que ses heures restent dans le projet et ne gonflent pas les totaux de votre activité."],
  ["catalogue", "Passer à vos propres projets",
    "Un catalogue est le dossier où BIOME enregistre vos projets, vos notes et les fichiers que vous avez préparés pour les partager. La démo utilise son propre dossier.",
    "Pour démarrer, cliquez sur « Créer un catalogue… », puis sur « Nouveau projet » dans Projets. Si vous avez déjà un catalogue, ouvrez « Catalogues récents » pour le retrouver."],
];
const lastDemoStage = demoSteps.length - 1;
q('#demo-lesson-progress').max = demoSteps.length;
const demoStorageKey = 'biome-guided-demo';
let demoTour;
try { demoTour = JSON.parse(localStorage.getItem(demoStorageKey)); } catch {}
if (Number.isInteger(demoTour?.stage)) {
  const legacyStages = ['scope', 'note', 'timeline', 'files', 'delivery', 'report', 'catalogue', 'catalogue'];
  demoTour.stage = legacyStages[demoTour.stage] || 'group';
}

function saveDemoTour(changes) {
  demoTour = {...demoTour, ...changes};
  try { localStorage.setItem(demoStorageKey, JSON.stringify(demoTour)); } catch {}
  q('#demo-resume').textContent = biomeText(demoTour.finished ? 'Rejouer la démo guidée' : 'Reprendre la démo guidée');
}

async function startDemoTour(event) {
  const button = event.currentTarget;
  const replay = button.id === 'demo-replay';
  const status = q('#' + button.id + '-status');
  button.disabled = true;
  status.textContent = biomeText('Ouverture de la démo…');
  try {
    let example = q('#demo-banner').hidden ? null : projects.find(project => project.guided_demo);
    if (!example) {
      await conservationPost('/api/demo-install', {quick: true});
      projectKey = null;
      await loadHome();
      example = projects.find(project => project.guided_demo);
    }
    if (!example) throw new Error(biomeText('Le projet de démonstration est introuvable.'));
    const fresh = replay || !demoTour || demoTour.key !== example.key || demoTour.finished;
    if (fresh) {
      demoTour = null;
      saveDemoTour({key: example.key, run: crypto.randomUUID().slice(0, 6), stage: 'group', paused: false, finished: false});
    } else {
      saveDemoTour({paused: false});
    }
    showSpace('#home');
    await openProject(example.key);
    if (data?.project_key !== example.key) throw new Error(q('#error').textContent);
    if (fresh) resetDirectoryEditor();
    enterDemoStage(demoTour.stage);
    status.textContent = '';
  } catch (error) {
    status.textContent = error.message;
  } finally {
    button.disabled = false;
  }
}

for (const id of ['demo-resume', 'demo-quick-start', 'demo-replay']) {
  q('#' + id).onclick = startDemoTour;
}

function enterDemoStage(stage) {
  if (stage === 'delivery' && !demoTour.deliveryBaseline) {
    saveDemoTour({stage, deliveryBaseline: (data.deliveries || []).map(item => item.id)});
  } else {
    saveDemoTour({stage});
  }
  setEditorOpen('framing-form', false);
  if (stage === 'group' || stage === 'contact') {
    if (q('#directory-view').hidden) q('#open-directory').click();
  } else if (stage === 'project') {
    setEditorOpen('new-project-form', false);
    showSpace('#home');
  }
  else if (stage === 'report') q('#open-report').click();
  else if (stage === 'catalogue') q('#open-maintenance').click();
  else {
    showSpace('#project-workspace');
    showView(stage === 'files' ? 'files' : stage === 'delivery' ? 'deliveries' : 'notebook');
    showNotebookView(stage === 'timeline' ? 'timeline' : 'entries');
  }
  focusDemoPanel();
}

function focusDemoPanel() {
  renderDemoLesson();
  if (demoPanel.hidden) return;
  q('#demo-lesson-title').focus({preventScroll: true});
  demoPanel.scrollIntoView({block: 'start'});
}

function demoDraft(...stages) {
  if (!demoPanel.hidden && stages.includes(demoTour?.stage)) return demoTour;
}

function currentDemoDraft(draft) {
  return draft && draft.run === demoTour?.run && draft.stage === demoTour.stage
    && demoTour.key === projectKey && !q('#demo-banner').hidden;
}

function openDemoDirectoryForm(kind) {
  createDirectoryItem(kind);
  q('#directory-name').value = biomeText(kind === 'groups' ? 'Labo Démo' : 'Camille Démo') + ' ' + demoTour.run;
}

function demoDirectoryDraft(payload) {
  if (payload.edit_id) return;
  const draft = demoDraft(payload.kind === 'groups' ? 'group' : 'contact');
  if (draft?.stage === 'contact' && !draft.contact && payload.group_id !== draft.group.id) {
    throw new Error(biomeText('Pour cet exercice, choisissez le groupe créé à l’étape précédente.'));
  }
  return draft;
}

function recordDemoDirectorySave(draft, payload, records) {
  if (!currentDemoDraft(draft) || demoTour[draft.stage]) return false;
  const {id, name} = records[payload.kind].find(item => item.name === payload.name.trim());
  saveDemoTour({[draft.stage]: {id, name}});
  return true;
}

let preparedDemoProjectRun;
async function openDemoProjectForm() {
  if (preparedDemoProjectRun !== demoTour.run) {
    preparedDemoProjectRun = demoTour.run;
    q('#new-project-form').reset();
    resetRequestImport();
    q('#new-title').value = biomeText('Projet d’essai') + ' ' + demoTour.run;
    q('#new-contact').value = demoTour.contact.name;
    q('#new-request').value = biomeText('Pouvez-vous m’aider à annoter une image d’exemple ?');
  }
  await q('#new-project').onclick();
}

function demoProjectDraft(payload) {
  const draft = demoDraft('project');
  if (!draft || draft.createdProjectKey || payload.contact.trim() !== draft.contact.name) return;
  if (payload.group.trim() !== draft.group.name) {
    throw new Error(biomeText('Pour cet exercice, sélectionnez le groupe proposé pour l’utilisateur fictif.'));
  }
  return draft;
}

function recordDemoProject(draft, project) {
  if (!currentDemoDraft(draft)) return false;
  saveDemoTour({createdProjectKey: project.key});
  return true;
}

function writeDemoNote() {
  showView('notebook');
  showNotebookView('entries');
  if (q('#form').hidden || editingId !== null) q('#compose').click();
  q('#text').focus();
  q('#form').scrollIntoView({block: 'start'});
}

function demoNoteDraft() {
  if (editingId === null) return demoDraft('note');
}

function recordDemoNote(draft, entry) {
  if (currentDemoDraft(draft) && !draft.noteId) {
    saveDemoTour({noteId: entry.id});
  }
}

function prepareDemoDelivery() {
  showView('deliveries');
  if (q('#delivery-form').hidden) q('#new-delivery').click();
  const target = q('#ds-selection').hidden ? '#ds-create' : '#ds-search';
  q(target).focus({preventScroll: true});
  q('#delivery-form').scrollIntoView({block: 'start'});
}

function renderDemoLesson() {
  const previousStage = demoPanel.hidden ? null : demoPanel.dataset.stage;
  const stage = demoTour?.stage;
  const index = demoSteps.findIndex(([id]) => id === stage);
  const expectedView = {group: '#directory-view', contact: '#directory-view', project: '#home',
    report: '#activity-report', catalogue: '#maintenance-view'}[stage] || '#project-workspace';
  demoPanel.hidden = index < 0 || demoTour.paused || demoTour.finished
    || q('#demo-banner').hidden || q(expectedView).hidden
    || demoTour.key !== projectKey || data?.project_key !== projectKey
    || data.project.guided_demo !== true;
  if (demoPanel.hidden) return;
  demoPanel.dataset.stage = stage;
  let [, title, description, example] = demoSteps[index];
  const note = data.entries.find(entry => entry.id === demoTour.noteId);
  const delivery = stage === 'delivery' && demoTour.deliveryBaseline
    && (data.deliveries || []).find(item => !demoTour.deliveryBaseline.includes(item.id));
  const justCompletedAction = previousStage === stage && !demoAction.hidden
    && ((stage === 'note' && note) || delivery);
  const exerciseComplete = {group: demoTour.group, contact: demoTour.contact, project: demoTour.createdProjectKey}[stage];
  if (exerciseComplete) {
    if (stage === 'group') {
      description = 'Le groupe « {group} » est enregistré. Vous pouvez maintenant lui ajouter un membre.';
    } else if (stage === 'contact') {
      description = '« {contact} » apparaît maintenant dans la colonne « Membres » de « {group} ».';
    } else {
      description = 'Votre projet d’essai a été créé avec le groupe « {group} ».';
      example = 'La suite se déroule dans un projet déjà préparé avec une image d’exemple à retrouver et à partager.';
    }
  }
  const exerciseText = message => biomeText(message).replace(/\{(group|contact)\}/g, (_, kind) => demoTour[kind]?.name || '');
  q('#demo-lesson-title').textContent = biomeText(title);
  q('#demo-lesson-step').textContent = biomeText('Démo guidée · Étape {step} sur {total}')
    .replace('{step}', index + 1).replace('{total}', demoSteps.length);
  q('#demo-lesson-progress').value = index + 1;
  q('#demo-lesson-copy').textContent = exerciseText(description);
  q('#demo-lesson-example').textContent = exerciseText(example);
  demoAction.hidden = true;
  demoDownload.hidden = true;
  demoNext.hidden = false;
  demoNext.textContent = biomeText(index === lastDemoStage ? 'Terminer le parcours' : 'Étape suivante');
  demoNext.onclick = () => {
    if (index < lastDemoStage) enterDemoStage(demoSteps[index + 1][0]);
    else {
      saveDemoTour({finished: true});
      renderDemoLesson();
      q('#catalogue-new').focus({preventScroll: true});
    }
  };

  if (['group', 'contact', 'project'].includes(stage) && !exerciseComplete) {
    demoAction.hidden = false;
    demoNext.hidden = true;
    const actions = {
      group: ['Ajouter un groupe', () => openDemoDirectoryForm('groups')],
      contact: ['Ajouter un utilisateur', () => openDemoDirectoryForm('contacts')],
      project: ['Nouveau projet', openDemoProjectForm],
    };
    demoAction.textContent = biomeText(actions[stage][0]);
    demoAction.onclick = actions[stage][1];
  } else if (stage === 'scope') {
    demoAction.hidden = false;
    demoAction.textContent = biomeText('Voir l’objectif et la prochaine action');
    demoAction.onclick = () => q('#edit-framing').click();
  } else if (stage === 'note' && !note) {
    demoAction.hidden = false;
    demoAction.textContent = biomeText('Écrire ma note');
    demoAction.onclick = writeDemoNote;
    demoNext.hidden = true;
  } else if (stage === 'delivery' && !delivery) {
    demoAction.hidden = false;
    demoAction.textContent = biomeText('Préparer une livraison');
    demoAction.onclick = prepareDemoDelivery;
    demoNext.hidden = true;
  } else if (stage === 'delivery') {
    q('#demo-lesson-copy').textContent = biomeText('Ouvrez le ZIP téléchargé et extrayez son contenu. Le fichier README.html s’ouvre dans votre navigateur et présente les éléments que vous avez choisis.');
    q('#demo-lesson-example').textContent = biomeText('Envoyez le ZIP entier pour que votre destinataire ait aussi les fichiers.');
    demoDownload.hidden = false;
    demoDownload.href = api('/api/delivery?id=' + encodeURIComponent(delivery.id));
  }
  demoNext.classList.toggle('primary', demoAction.hidden && demoDownload.hidden);
  if (justCompletedAction) {
    (stage === 'delivery' ? demoDownload : demoNext).focus({preventScroll: true});
    demoPanel.scrollIntoView({block: 'start'});
  }
}

if (demoTour?.finished) q('#demo-resume').textContent = biomeText('Rejouer la démo guidée');

q('#demo-lesson-pause').onclick = () => {
  saveDemoTour({paused: true});
  renderDemoLesson();
  q('#context-help').focus({preventScroll: true});
};

const languagePicker = q('#settings-language');
const languageReload = q('#settings-language-reload');
let savedLanguage = document.documentElement.lang;

function applyTheme(theme) {
  const selected = theme === 'graphite' ? 'graphite' : 'pandora';
  document.documentElement.dataset.theme = selected;
  themePicker.value = selected;
}

async function settingsGet(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(biomeText("Informations indisponibles."));
  return response.json();
}

function settingsFeedback(message) {
  const feedback = q('#settings-feedback');
  feedback.textContent = message;
  feedback.hidden = !message;
}

settingsGet('/api/preferences').then(preferences => {
  applyTheme(preferences.theme);
  themePicker.disabled = false;
  savedLanguage = preferences.language;
  languagePicker.value = savedLanguage;
  languagePicker.disabled = false;
  languageReload.hidden = savedLanguage === document.documentElement.lang;
}).catch(() => settingsFeedback(biomeText("Impossible de lire la préférence de thème. Rechargez BIOME pour réessayer.")));

languagePicker.onchange = async () => {
  languagePicker.disabled = true;
  const status = q('#settings-language-status');
  try {
    const result = await conservationPost('/api/preferences', {language: languagePicker.value});
    savedLanguage = result.language;
    languageReload.hidden = savedLanguage === document.documentElement.lang;
    status.textContent = languageReload.hidden ? '' : biomeText('Langue enregistrée. Rechargez la page pour appliquer le choix.');
  } catch (error) {
    languagePicker.value = savedLanguage;
    status.textContent = error.message;
  } finally {
    languagePicker.disabled = false;
  }
};
languageReload.onclick = () => location.reload();

themePicker.onchange = async () => {
  themePicker.disabled = true;
  settingsFeedback('');
  try {
    const preferences = await conservationPost('/api/preferences', {theme: themePicker.value});
    applyTheme(preferences.theme);
    settingsFeedback(biomeText("Thème enregistré."));
  } catch (error) {
    applyTheme(document.documentElement.dataset.theme);
    settingsFeedback(error.message);
  } finally {
    themePicker.disabled = false;
  }
};

q('#open-settings').onclick = async () => {
  showSpace('#settings-view');
  const about = q('#settings-about');
  about.textContent = biomeText("Chargement…");
  try {
    const info = await settingsGet('/api/about');
    about.textContent = `${info.name} ${info.version}${biomeText(" · Format de projet ")}${info.project_format}${biomeText(" · Format de catalogue ")}${info.catalogue_format}`;
  } catch (error) {
    about.textContent = error.message;
  }
};

const ollamaConnection = q('#ollama-connect');
const ollamaModel = q('#ollama-model');
const timelineButton = q('#timeline-generate');
const timelineStatus = q('#timeline-status');
const enabledTimelines = new Set();
const timelineAttempts = new Map();
let timelineView = 0;
let timelineBusy = false;

function showNotebookView(view) {
  const timeline = view === 'timeline';
  if (timeline && !q('#notebook-entries-view').hidden) q('#status').textContent = '';
  q('#project-timeline').hidden = !timeline;
  q('#notebook-entries-view').hidden = timeline;
  q('#show-notebook-entries').setAttribute('aria-pressed', String(!timeline));
  q('#show-notebook-timeline').setAttribute('aria-pressed', String(timeline));
  updateNotebookActions();
}

q('#show-notebook-entries').onclick = () => showNotebookView('entries');
q('#show-notebook-timeline').onclick = () => showNotebookView('timeline');

function resetTimeline() {
  timelineView++;
  showNotebookView('entries');
  timelineButton.disabled = true;
  timelineStatus.textContent = '';
  q('#timeline-stations').replaceChildren();
}

function renderTimeline() {
  const stations = q('#timeline-stations');
  stations.replaceChildren();
  for (const entry of [...data.entries].reverse()) {
    const station = document.createElement('li');
    const button = document.createElement('button');
    button.type = 'button';
    button.dataset.tooltip = biomeText("Ouvrir cette entrée dans le cahier.");
    const date = document.createElement('strong');
    const [day, clock] = entry.date_source.split(' ');
    date.textContent = day;
    const time = document.createElement('span');
    time.className = 'timeline-time';
    time.textContent = clock?.slice(0, 5) || '';
    date.append(time);
    const kind = document.createElement('small');
    kind.textContent = types[entry.type] || entry.type;
    const summary = document.createElement('span');
    summary.className = 'timeline-summary';
    const preview = document.createElement('div');
    renderNoteBody(preview, editableBody(entry, entry.text, true), entry.body_format);
    const excerpt = noteDisplayText(preview).trim().replace(/\s+/g, ' ');
    summary.textContent = entry.timeline_summary || (excerpt.length > 140 ? excerpt.slice(0, 137) + '…' : excerpt);
    if (!entry.timeline_summary) kind.textContent += ' · Extrait';
    button.onclick = () => {
      showNotebookView('entries');
      q('#clear-search').click();
      const note = document.getElementById('item-' + entry.id);
      if (!note) return;
      const detail = note.querySelector('details');
      if (detail) detail.open = true;
      note.tabIndex = -1;
      note.focus({preventScroll: true});
      note.scrollIntoView({block: 'center'});
    };
    button.append(date, kind, summary);
    station.append(button);
    stations.append(station);
  }
  const missing = data.entries.filter(entry => !entry.timeline_summary);
  const id = data.project.id;
  timelineButton.disabled = timelineBusy || !missing.length;
  timelineButton.textContent = enabledTimelines.has(id) ? biomeText("Actualiser les résumés") : biomeText("Activer les résumés IA");
  if (!data.entries.length) timelineStatus.textContent = biomeText("Les entrées du cahier apparaîtront ici.");
  const revision = JSON.stringify(missing.map(entry => entry.revision));
  if (enabledTimelines.has(id) && missing.length && !timelineBusy && ollamaModel.value
      && timelineAttempts.get(id) !== revision) {
    generateTimeline(id, revision);
  }
}

timelineButton.onclick = () => {
  if (!ollamaModel.value || ollamaModel.disabled) {
    timelineStatus.textContent = biomeText("Choisissez un modèle dans Paramètres → Ollama.");
    return;
  }
  const id = data.project.id;
  enabledTimelines.add(id);
  timelineAttempts.delete(id);
  renderTimeline();
};

async function generateTimeline(id, revision) {
  const view = timelineView;
  timelineAttempts.set(id, revision);
  timelineBusy = true;
  timelineButton.disabled = true;
  timelineStatus.textContent = biomeText("Préparation des résumés…");
  try {
    const job = await conservationPost(api('/api/summarize-timeline'), {model: ollamaModel.value});
    for (;;) {
      await new Promise(resolve => setTimeout(resolve, 1100));
      const response = await fetch('/api/ollama-note?id=' + encodeURIComponent(job.id),
        {headers: {'X-Biome-Token': token}});
      if (!response.ok) throw new Error(biomeText("Progression indisponible. Réessayez."));
      const state = await response.json();
      if (state.state === 'running') {
        if (view === timelineView) timelineStatus.textContent = `${state.completed} / ${state.total}${biomeText(" entrées traitées…")}`;
        continue;
      }
      if (view === timelineView) {
        await load();
        if (view === timelineView) timelineStatus.textContent = state.error || (
          state.failed ? 'Certains résumés restent à générer.' : biomeText("Résumés à jour.")
        );
      }
      break;
    }
  } catch (error) {
    if (view === timelineView) timelineStatus.textContent = error.message;
  } finally {
    timelineBusy = false;
    if (data?.project_key === projectKey) {
      timelineButton.disabled = data.entries.every(entry => entry.timeline_summary);
    }
  }
}

const projectLanguage = q('#project-language');
const translationProgress = q('#translation-progress');
let translationView = 0;
let translationBusy = false;

function resetProjectTranslation() {
  translationView++;
  translationProgress.textContent = '';
  q('#project-translation').open = false;
  q('#delivery-language').value = 'original';
  projectLanguage.disabled = true;
  q('#translate-project').disabled = true;
}

function renderProjectTranslation() {
  projectLanguage.value = data.translation_language;
  projectLanguage.disabled = translationBusy;
  q('#translate-project').disabled = translationBusy;
}

function appendEntryTranslation(card, entry) {
  const target = data.translation_language;
  const text = entry.translations?.[target];
  if (!text) return;
  const details = document.createElement('details');
  details.className = 'entry-translation';
  const summary = document.createElement('summary');
  summary.textContent = target === 'en' ? biomeText("Traduction · English") : biomeText("Traduction · Français");
  const body = document.createElement('div');
  renderNoteBody(body, text, 'plain');
  details.append(summary, body);
  card.append(details);
}

projectLanguage.onchange = async () => {
  const view = translationView;
  projectLanguage.disabled = true;
  q('#translate-project').disabled = true;
  try {
    const result = await conservationPost(api('/api/project-language'), {language: projectLanguage.value});
    if (view !== translationView) return;
    data.translation_language = result.language;
    translationProgress.textContent = '';
    render(false);
  } catch (error) {
    if (view === translationView) translationProgress.textContent = error.message;
  } finally {
    if (view === translationView) renderProjectTranslation();
  }
};

q('#translate-project').onclick = async () => {
  if (!ollamaModel.value || ollamaModel.disabled) {
    translationProgress.textContent = biomeText("Choisissez un modèle dans Paramètres → Ollama.");
    return;
  }
  const view = translationView;
  translationBusy = true;
  renderProjectTranslation();
  translationProgress.textContent = biomeText("Démarrage de la traduction…");
  try {
    const job = await conservationPost(api('/api/translate-project'), {model: ollamaModel.value});
    for (;;) {
      await new Promise(resolve => setTimeout(resolve, 1100));
      const response = await fetch('/api/ollama-note?id=' + encodeURIComponent(job.id),
        {headers: {'X-Biome-Token': token}});
      if (!response.ok) throw new Error(biomeText("Progression indisponible. Vous pouvez relancer le lot."));
      const state = await response.json();
      if (state.state === 'running') {
        if (view === translationView) translationProgress.textContent = `${state.completed} / ${state.total}${biomeText(" notes traitées…")}`;
        continue;
      }
      if (view === translationView) {
        await load();
        if (view === translationView) {
          translationProgress.textContent = state.state === 'error' ? state.error
            : `${state.total - state.failed} / ${state.total}${biomeText(" notes disponibles dans la langue cible.")}`;
        }
      }
      break;
    }
  } catch (error) {
    if (view === translationView) translationProgress.textContent = error.message;
  } finally {
    translationBusy = false;
    if (data?.project_key === projectKey) renderProjectTranslation();
  }
};

ollamaConnection.onclick = async () => {
  const status = q('#ollama-status');
  ollamaConnection.disabled = true;
  ollamaModel.disabled = true;
  status.textContent = biomeText("Connexion à Ollama…");
  try {
    const selected = ollamaModel.value;
    const {models} = await conservationPost('/api/ollama-models', {});
    ollamaModel.replaceChildren(new Option(biomeText("Choisir un modèle"), ''),
      ...models.map(model => new Option(model, model)));
    ollamaModel.value = models.includes(selected) ? selected : models.length === 1 ? models[0] : '';
    ollamaModel.disabled = !models.length;
    status.textContent = models.length ? biomeText("Ollama est accessible.") : biomeText("Aucun modèle local installé.");
  } catch (error) {
    ollamaModel.value = '';
    status.textContent = error.message;
  } finally {
    ollamaConnection.disabled = false;
  }
};

const aiToggle = q('#note-ai-toggle');
const aiToolbar = q('#note-ai-tools');
const aiButtons = [...aiToolbar.querySelectorAll('[data-note-ai]')];

function showAiTools(open) {
  aiToolbar.hidden = !open;
  aiToggle.setAttribute('aria-expanded', String(open));
}

aiToggle.onclick = () => showAiTools(aiToolbar.hidden);
aiToggle.closest('.note-editor').addEventListener('keydown', event => {
  if (event.key !== 'Escape' || aiToolbar.hidden) return;
  event.stopPropagation();
  showAiTools(false);
  aiToggle.focus();
});

for (const button of aiButtons) {
  button.onclick = () => runNoteAi(button);
}

let aiOriginal = null;

function setAiOriginal(note) {
  aiOriginal = note || null;
  const button = q('#note-ai-original');
  button.hidden = !aiOriginal || (
    aiOriginal.text === originalNote.text && aiOriginal.body_format === originalNote.body_format
  );
  const exact = aiOriginal?.before_replacement === true;
  button.textContent = exact ? biomeText("Rétablir le texte avant l’IA") : biomeText("Récupérer la copie IA archivée");
  button.dataset.tooltip = exact
    ? 'Récupérer le brouillon qui précédait la dernière carte appliquée.'
    : biomeText("Récupérer le texte conservé par un aperçu précédent.");
}

function replaceAiDraft(note, original) {
  setNoteEditor(note.text, note.body_format);
  setAiOriginal(original);
  q('#text').focus();
}

q('#note-ai-original').onclick = () => {
  if (aiOriginal) replaceAiDraft(aiOriginal, aiOriginal);
};
q('#ollama-close').onclick = () => q('#ollama-result').close();

async function runNoteAi(button) {
  const status = q('#ollama-summary-status');
  const result = q('#ollama-result');
  const editor = q('#text');
  const source = readNoteEditor();
  if (!source) return;
  const sourceHtml = editor.innerHTML;
  const text = editor.innerText.trim();
  const current = () => q('#text') === editor && !q('#form').hidden;
  if (!ollamaModel.value || ollamaModel.disabled) {
    status.textContent = biomeText("Choisissez un modèle dans Paramètres → Ollama.");
    return;
  }
  if (!text) {
    status.textContent = biomeText("Saisissez une note.");
    return;
  }
  aiToggle.focus();
  for (const tool of aiButtons) tool.disabled = true;
  status.textContent = biomeText("Génération en cours…");
  try {
    const request = await fetch('/api/ollama-note', {
      method: 'POST',
      headers: {'X-Biome-Token': token, 'Content-Type': 'application/json'},
      body: JSON.stringify({model: ollamaModel.value, text, action: button.dataset.noteAi}),
    });
    if (request.status === 404) {
      throw new Error(biomeText("Cette instance de BIOME ne reconnaît pas les outils IA. Ouvrez le nouvel aperçu."));
    }
    const job = await request.json();
    if (!request.ok) throw new Error(job.error || biomeText("Impossible de lancer la génération."));
    while (current()) {
      await new Promise(resolve => setTimeout(resolve, 800));
      const response = await fetch('/api/ollama-note?id=' + encodeURIComponent(job.id),
        {headers: {'X-Biome-Token': token}});
      if (!response.ok) throw new Error(biomeText("Proposition indisponible."));
      const state = await response.json();
      if (state.state === 'running') continue;
      if (state.state === 'error') throw new Error(state.error);
      if (current() && !q('#project-workspace').hidden && !q('#panel-notebook').hidden) {
        status.textContent = '';
        q('#ollama-result-title').textContent = button.textContent;
        const cards = q('#ollama-cards');
        cards.replaceChildren();
        for (const proposal of state.cards) {
          const card = document.createElement('button');
          card.type = 'button';
          const title = document.createElement('strong');
          title.textContent = proposal.label;
          const content = document.createElement('span');
          content.textContent = proposal.text;
          card.append(title, content);
          card.onclick = () => {
            result.close();
            if (!current() || editor.innerHTML !== sourceHtml) {
              status.textContent = biomeText("Le brouillon a changé. Relancez la génération.");
              return;
            }
            replaceAiDraft({text: proposal.text, body_format: 'plain'}, {...source, before_replacement: true});
          };
          cards.append(card);
        }
        result.showModal();
      } else if (current()) {
        status.textContent = '';
      }
      break;
    }
  } catch (error) {
    if (current()) status.textContent = error.message;
  } finally {
    for (const tool of aiButtons) tool.disabled = false;
  }
}

let entryFileDraft = [];

function setEntryFileDraft(paths) {
  entryFileDraft = paths;
  const box = q('#entry-file-draft');
  q('#entry-file-error').textContent = '';
  box.replaceChildren();
  for (const path of paths) {
    const row = document.createElement('p');
    row.className = 'selected-path row';
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.textContent = biomeText("Retirer le lien");
    remove.onclick = () => setEntryFileDraft(entryFileDraft.filter(item => item !== path));
    row.append(path, remove);
    box.append(row);
  }
}

q('#link-entry-file').onclick = async () => {
  const draft = entryFileDraft;
  try {
    const result = await conservationPost(api('/api/select-data'), {kind: 'file', purpose: 'entry-file'});
    if (draft === entryFileDraft && result.location) setEntryFileDraft([...new Set([...draft, result.location])]);
  } catch (error) {
    if (draft === entryFileDraft) q('#entry-file-error').textContent = error.message;
  }
};

function entryFileCard(link, entries, showContext) {
  const card = document.createElement('div');
  card.className = 'file-card';
  const name = document.createElement('strong');
  name.textContent = link.location.split(/[\\/]/).pop();
  const path = document.createElement('small');
  path.className = 'muted';
  path.textContent = link.location;
  const open = document.createElement('button');
  open.type = 'button';
  open.textContent = biomeText("Afficher dans l’Explorateur");
  const error = document.createElement('small');
  error.setAttribute('role', 'status');
  open.onclick = async () => {
    error.textContent = '';
    try {
      await conservationPost(api('/api/open-entry-file'), {id: entries[0].id, path: link.path});
    } catch (failure) {
      error.textContent = failure.message;
    }
  };
  card.append(name, path, open, error);
  if (showContext) {
    for (const entry of entries) {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = (types[entry.type] || entry.type) + ' · ' + entry.date_source;
      button.onclick = () => {
        q('#clear-search').click();
        showView('notebook');
        showNotebookView('entries');
        const note = document.getElementById('item-' + entry.id);
        note.tabIndex = -1;
        note.focus();
        note.scrollIntoView({block: 'center'});
      };
      card.append(button);
    }
  }
  return card;
}

function renderLinkedEntryFiles(box) {
  const files = new Map();
  for (const entry of data.entries) {
    for (const link of entry.file_links || []) {
      if (!files.has(link.location)) files.set(link.location, {link, entries: []});
      files.get(link.location).entries.push(entry);
    }
  }
  for (const {link, entries} of files.values()) box.append(entryFileCard(link, entries, true));
}

function tagKey(label) {
  return label.normalize('NFC').toLocaleLowerCase('fr');
}

function renderTagFilter() {
  const filter = q('#notebook-tag');
  const selected = filter.value;
  const tags = new Map();
  for (const entry of data.entries) {
    for (const label of entry.tags || []) {
      const key = tagKey(label);
      if (!tags.has(key)) tags.set(key, label);
    }
  }
  filter.replaceChildren(new Option(biomeText("Tous les tags"), ''));
  for (const [key, label] of [...tags].sort((a, b) => a[1].localeCompare(b[1], document.documentElement.lang))) {
    filter.add(new Option(label, key));
  }
  filter.value = tags.has(selected) ? selected : '';
}

function entryTags(tags) {
  const list = document.createElement('div');
  list.className = 'entry-tags';
  const seen = new Set();
  for (const label of tags) {
    const key = tagKey(label);
    if (seen.has(key)) continue;
    seen.add(key);
    let hash = 0;
    for (const character of key) hash = (Math.imul(hash, 31) + character.codePointAt(0)) >>> 0;
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'entry-tag';
    button.dataset.tone = ['cyan', 'blue', 'violet', 'green', 'amber', 'pink'][hash % 6];
    button.dataset.tooltip = biomeText("Filtrer le cahier sur ce tag");
    button.textContent = label;
    button.setAttribute('aria-pressed', String(q('#notebook-tag').value === key));
    button.onclick = () => {
      const filter = q('#notebook-tag');
      filter.value = filter.value === key ? '' : key;
      render(false);
      filter.focus();
    };
    list.append(button);
  }
  return list;
}

function entryDuration() {
  const hours = q('#entry-hours').value;
  const minutes = q('#minutes').value;
  return hours === '' && minutes === '' ? null : Number(hours) * 60 + Number(minutes);
}

function setEntryDuration(minutes) {
  q('#entry-hours').value = minutes === null ? '' : Math.floor(minutes / 60);
  q('#minutes').value = minutes === null ? '' : minutes % 60;
  q('#minutes').setCustomValidity('');
}

for (const selector of ['#entry-hours', '#minutes']) {
  q(selector).addEventListener('input', () => {
    q('#minutes').setCustomValidity(entryDuration() > 1440 ? 'La durée maximale d’une entrée est de 24 heures.' : '');
  });
}

function appendNoteInline(parent, text, nested = false) {
  let offset = 0;
  for (const match of text.matchAll(/\x60([^\x60]+)\x60|\*\*(.+?)\*\*|(?<![\p{L}\p{N}_])_([^_]+)_(?![\p{L}\p{N}_])/gu)) {
    const [, code, bold, italic] = match;
    parent.append(text.slice(offset, match.index));
    const span = document.createElement(code ? 'code' : bold ? 'strong' : 'em');
    const content = code ?? bold ?? italic;
    if (code || nested) span.textContent = content;
    else appendNoteInline(span, content, true);
    parent.append(span);
    offset = match.index + match[0].length;
  }
  parent.append(text.slice(offset));
}

function renderNoteBody(box, text, format, editing = false) {
  box.classList.add('note-body');
  box.replaceChildren();
  if (format === 'rich') {
    renderRichNote(box, text, editing);
    return;
  }
  if (format !== 'markdown') {
    if (editing && text.includes('\n')) {
      for (const line of text.split('\n')) {
        const paragraph = document.createElement('div');
        paragraph.append(line || document.createElement('br'));
        box.append(paragraph);
      }
    } else {
      box.textContent = text;
    }
    return;
  }
  let block;
  for (const line of text.split('\n')) {
    if (!line.trim()) {
      block = null;
      continue;
    }
    const item = line.match(/^\s*(?:[-*+] |(\d{1,9})[.)] )(.*)$/);
    const tag = item ? (item[1] ? 'OL' : 'UL') : 'P';
    if (block?.tagName !== tag) {
      block = document.createElement(tag);
      if (tag === 'OL') block.start = Number(item[1]);
      box.append(block);
    }
    if (item) {
      const li = document.createElement('li');
      appendNoteInline(li, item[2]);
      block.append(li);
    } else {
      if (block.hasChildNodes()) block.append(document.createElement('br'));
      appendNoteInline(block, line);
    }
  }
}


const noteTags = new Map([
  ['B', 'strong'], ['STRONG', 'strong'], ['I', 'em'], ['EM', 'em'], ['CODE', 'code'],
  ['DIV', 'div'], ['P', 'p'], ['BR', 'br'], ['UL', 'ul'], ['OL', 'ol'], ['LI', 'li'],
]);

function cleanNoteContent(source, target, editing = false) {
  for (const node of source.childNodes) {
    if (node.nodeType === Node.TEXT_NODE) {
      target.append(node.data);
      continue;
    }
    if (node.nodeType !== Node.ELEMENT_NODE || node.namespaceURI !== 'http://www.w3.org/1999/xhtml') continue;
    const monospace = node.tagName === 'FONT' && node.getAttribute('face') === 'monospace';
    const tag = monospace ? 'code' : noteTags.get(node.tagName);
    if (!tag) {
      if (['SPAN', 'FONT'].includes(node.tagName)) cleanNoteContent(node, target, editing);
      continue;
    }
    const element = document.createElement(editing && tag === 'code' ? 'font' : tag);
    if (editing && tag === 'code') element.setAttribute('face', 'monospace');
    if (tag === 'ol' && node.hasAttribute('start')) element.start = node.start;
    if (tag === 'li' && node.hasAttribute('value')) element.value = node.value;
    cleanNoteContent(node, element, editing);
    target.append(element);
  }
}

function renderRichNote(box, text, editing) {
  const template = document.createElement('template');
  template.innerHTML = text;
  cleanNoteContent(template.content, box, editing);
}

function noteDisplayText(box) {
  return Array.from(box.childNodes, node => {
    if (node.nodeType === Node.TEXT_NODE) return node.data;
    const text = noteDisplayText(node);
    return /^(DIV|P|BR|UL|OL|LI)$/.test(node.tagName) ? text + '\n' : text;
  }).join('');
}

let noteEditor = q('#text');
let originalNote;
let noteSelection;
const noteTools = [...document.querySelectorAll('[data-note-command]')];

function noteError(message) {
  const error = q('#note-editor-error');
  error.hidden = !message;
  error.textContent = message;
  noteEditor.setAttribute('aria-invalid', String(Boolean(message)));
}

function setNoteEditor(text, format = 'plain') {
  showAiTools(false);
  if (q('#ollama-result').open) q('#ollama-result').close();
  setAiOriginal(null);
  q('#ollama-summary-status').textContent = '';
  // Use a fresh editing host so an undo from another note cannot restore its text here.
  const editor = noteEditor.cloneNode(false);
  noteEditor.replaceWith(editor);
  noteEditor = editor;
  renderNoteBody(editor, text, format, true);
  originalNote = {text, body_format: format, html: editor.innerHTML};
  noteSelection = null;
  noteError('');
  refreshNoteTools();
}

function readNoteEditor() {
  const plain = noteEditor.innerText.trim();
  const clean = document.createElement('div');
  cleanNoteContent(noteEditor, clean);
  const formatted = clean.querySelector('strong, em, code, ul, ol');
  const note = noteEditor.innerHTML === originalNote.html
    ? {text: originalNote.text, body_format: originalNote.body_format}
    : {text: formatted ? clean.innerHTML : plain, body_format: formatted ? 'rich' : 'plain'};
  if (!plain || Array.from(note.text).length > 50000) {
    noteError(plain ? 'La note dépasse la limite de 50 000 caractères.' : biomeText("Saisissez le texte de la note."));
    noteEditor.focus();
    return null;
  }
  return note;
}

function inNote(selection) {
  return selection.rangeCount && noteEditor.contains(selection.anchorNode) && noteEditor.contains(selection.focusNode);
}

function noteToolActive(command) {
  return command === 'fontName'
    ? document.queryCommandValue(command) === 'monospace'
    : document.queryCommandState(command);
}

function refreshNoteTools() {
  const selected = inNote(window.getSelection());
  for (const button of noteTools) {
    const command = button.dataset.noteCommand;
    if (button.hasAttribute('aria-pressed')) {
      button.setAttribute('aria-pressed', String(Boolean(selected && noteToolActive(command))));
    } else {
      button.disabled = !noteSelection || !document.queryCommandEnabled(command);
    }
  }
}

document.addEventListener('selectionchange', () => {
  const selection = window.getSelection();
  if (inNote(selection)) {
    noteSelection = selection.getRangeAt(0).cloneRange();
    refreshNoteTools();
  }
});

for (const button of noteTools) {
  button.onmousedown = event => event.preventDefault();
  button.onclick = () => {
    const selection = window.getSelection();
    if (document.activeElement !== noteEditor || !inNote(selection)) {
      const range = inNote(selection) ? selection.getRangeAt(0).cloneRange() : noteSelection;
      noteEditor.focus();
      if (range && noteEditor.contains(range.commonAncestorContainer)) {
        selection.removeAllRanges();
        selection.addRange(range);
      }
    }
    const command = button.dataset.noteCommand;
    const font = command === 'fontName' ? (noteToolActive(command) ? 'Biome Sans' : 'monospace') : null;
    // Chromium's editing commands keep toolbar actions in the same undo history as typing.
    document.execCommand(command, false, font);
    refreshNoteTools();
  };
}

const noteEditorFrame = q('.note-editor');
noteEditorFrame.addEventListener('input', () => {
  noteError('');
  refreshNoteTools();
});
noteEditorFrame.addEventListener('paste', event => {
  if (event.target !== noteEditor) return;
  event.preventDefault();
  document.execCommand('insertText', false, event.clipboardData.getData('text/plain'));
});
noteEditorFrame.addEventListener('drop', event => event.preventDefault());

let guideGeneration = 0;
let nextStepBase;
let pinDraft;

function guideFeedback(id, text) {
  const area = q(id);
  area.textContent = text;
  area.hidden = !text;
}

function resetProjectGuide() {
  guideGeneration++;
  q('#project-guide').inert = true;
  q('#project-next').inert = true;
  for (const id of ['#next-step', '#pin']) {
    q(id + '-form').hidden = true;
    q(id + '-save').disabled = false;
    guideFeedback(id + '-feedback', '');
  }
  for (const card of q('#project-guide').querySelectorAll('.guide-card')) card.inert = false;
  q('#next-step-edit').hidden = false;
  q('#next-step-value').textContent = '';
  q('#pinned-notes').replaceChildren();
}

const projectStatusHints = {
  Intake: 'Le périmètre du projet reste à préciser.',
  Preparing: 'Précisez ce qu’il faut préparer.',
  Active: 'Consignez l’action à reprendre.',
  Review: 'Les résultats sont à vérifier.',
  Completed: 'Retrouvez les versions transmises.',
  OnHold: 'Précisez ce qui permettra de reprendre.',
  'On Hold': 'Précisez ce qui permettra de reprendre.',
};

function renderProjectGuide() {
  const step = data.project.framing?.next_step;
  const state = data.project.status.value;
  const hint = projectStatusHints[state];
  const status = q('#project-status');
  if (hint) {
    status.setAttribute('data-tooltip', biomeText(hint));
    status.tabIndex = 0;
  } else {
    status.removeAttribute('data-tooltip');
    status.removeAttribute('tabindex');
  }
  q('#next-step-value').textContent = step || biomeText(hint || 'Aucune prochaine étape définie.');
  q('#next-step-value').classList.toggle('muted', !step);
  const actions = {Intake: 'Cadrer le projet', Completed: 'Voir les livraisons'};
  q('#next-step-edit').textContent = biomeText(step ? 'Modifier l’étape' : actions[state] || 'Définir une étape');
  renderPinnedNotes();
}

function closeNextStep() {
  q('#next-step-form').hidden = true;
  q('#next-step-edit').hidden = false;
  q('#next-step-edit').focus();
}

q('#next-step-edit').onclick = () => {
  nextStepBase = data.project.framing?.next_step || '';
  if (!nextStepBase && data.project.status.value === 'Intake') {
    q('#edit-framing').click();
    return;
  }
  if (!nextStepBase && data.project.status.value === 'Completed') {
    showView('deliveries', true);
    return;
  }
  q('#next-step-text').value = nextStepBase;
  guideFeedback('#next-step-feedback', '');
  q('#next-step-edit').hidden = true;
  q('#next-step-form').hidden = false;
  q('#next-step-text').focus();
};
q('#next-step-cancel').onclick = () => {
  guideFeedback('#next-step-feedback', '');
  closeNextStep();
};

async function saveGuideChange(button, route, payload, feedback, onSaved) {
  const generation = guideGeneration;
  const key = projectKey;
  const stillCurrent = () => guideGeneration === generation && projectKey === key;
  const card = button.closest('.guide-card, #project-next');
  card.inert = true;
  button.disabled = true;
  guideFeedback(feedback, '');
  try {
    const result = await conservationPost(api(route), payload);
    if (stillCurrent()) {
      card.inert = false;
      onSaved(result);
    }
  } catch (error) {
    if (stillCurrent()) guideFeedback(feedback, error.message);
  } finally {
    if (stillCurrent()) {
      card.inert = false;
      button.disabled = false;
    }
  }
}

q('#next-step-form').onsubmit = event => {
  event.preventDefault();
  if (q('#next-step-save').disabled) return;
  saveGuideChange(q('#next-step-save'), '/api/next-step', {
    base_next_step: nextStepBase,
    next_step: q('#next-step-text').value,
  }, '#next-step-feedback', result => {
    data.project.framing = result.framing;
    renderFraming();
    renderProjectGuide();
    closeNextStep();
    guideFeedback('#next-step-feedback', biomeText("Cadrage mis à jour."));
  });
};

function openPin(note) {
  if (q('#pin-save').disabled) return;
  pinDraft = note || {id: crypto.randomUUID(), revision: null, text: ''};
  q('#pin-text').value = pinDraft.text;
  guideFeedback('#pin-feedback', '');
  q('#pin-form').hidden = false;
  q('#pin-text').focus();
}

function closePin() {
  q('#pin-form').hidden = true;
  q('#pin-add').focus();
}

function renderPinnedNotes() {
  const box = q('#pinned-notes');
  box.replaceChildren();
  if (!data.pinned_notes?.length) {
    const empty = document.createElement('p');
    empty.className = 'muted';
    empty.textContent = biomeText("Gardez ici les informations à retrouver en rouvrant le projet.");
    box.append(empty);
    return;
  }
  for (const note of data.pinned_notes) {
    const card = document.createElement('article');
    card.className = 'pinned-note';
    const text = document.createElement('p');
    text.className = 'guide-text';
    text.textContent = note.text;
    const actions = document.createElement('div');
    actions.className = 'row';
    const edit = document.createElement('button');
    edit.type = 'button';
    edit.textContent = biomeText("Modifier");
    edit.onclick = () => openPin(note);
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.textContent = 'Retirer…';
    remove.onclick = () => {
      const dialog = q('#pin-remove-dialog');
      dialog.returnValue = '';
      dialog.showModal();
      dialog.onclose = () => {
        if (dialog.returnValue !== 'remove') return;
        saveGuideChange(remove, '/api/pinned-note', {id: note.id, revision: note.revision, remove: true}, '#pin-feedback', notes => {
          data.pinned_notes = notes;
          renderPinnedNotes();
          if (pinDraft?.id === note.id && !q('#pin-form').hidden) closePin();
          else q('#pin-add').focus();
          guideFeedback('#pin-feedback', biomeText("Note retirée."));
        });
      };
    };
    actions.append(edit, remove);
    card.append(text, actions);
    box.append(card);
  }
}

q('#pin-add').onclick = () => openPin();
q('#pin-cancel').onclick = () => {
  guideFeedback('#pin-feedback', '');
  closePin();
};
q('#pin-form').onsubmit = event => {
  event.preventDefault();
  if (q('#pin-save').disabled) return;
  saveGuideChange(q('#pin-save'), '/api/pinned-note', {
    id: pinDraft.id,
    revision: pinDraft.revision,
    text: q('#pin-text').value,
  }, '#pin-feedback', notes => {
    data.pinned_notes = notes;
    renderPinnedNotes();
    closePin();
    guideFeedback('#pin-feedback', biomeText("Note épinglée."));
  });
};

/* Context help and action descriptions are local and do not change application state. */
(() => {
  'use strict';
  const descriptions = {
    'nav-projects': biomeText("Retrouver les projets du catalogue et reprendre un cahier."),
    'open-directory': biomeText("Gérer les utilisateurs, les groupes et les catégories proposés dans les projets."),
    'open-report': biomeText("Consulter les heures et les projets sur une période, puis exporter le bilan."),
    'open-maintenance': biomeText("Ouvrir ou créer un catalogue, sauvegarder, restaurer et vérifier les accès."),
    'open-settings': biomeText("Changer le thème et consulter la version de BIOME."),
    'context-help': biomeText("Afficher les repères et les actions propres à cet écran."),
    'new-project': biomeText("Ouvrir le formulaire de création : titre, utilisateur et demande initiale."),
    'request-import-preview': biomeText("Lire les champs explicitement nommés dans le message et préremplir les champs vides. À vérifier avant création."),
    'request-import-clear': biomeText("Retirer le message préparé de cette création, avant son enregistrement."),
    'new-originals-pick': biomeText("Sélectionner le dossier des images originales. Son contenu ne sera pas copié."),
    'new-originals-clear': biomeText("Retirer ce choix de dossier du formulaire. Les images restent à leur place."),
    'create-project': biomeText("Créer le dossier documentaire avec la demande, puis ouvrir le cahier du projet."),
    'cancel-project': biomeText("Fermer le formulaire de création sans créer de projet."),
    'refresh-projects': biomeText("Relire le catalogue pour afficher les projets et leurs dernières informations."),
    'back-directory': biomeText("Revenir à la liste des projets du catalogue."),
    'directory-save': biomeText("Enregistrer l’utilisateur ou le groupe saisi dans l’annuaire."),
    'directory-cancel': biomeText("Quitter la modification de cette fiche sans enregistrer les changements saisis."),
    'vocabulary-save': biomeText("Enregistrer cette valeur dans la liste de catégories sélectionnée."),
    'vocabulary-cancel': biomeText("Quitter la modification de la catégorie sans enregistrer les changements saisis."),
    'back-report': biomeText("Revenir à la liste des projets."),
    'refresh-report': biomeText("Recalculer le bilan pour la période et les filtres actuellement sélectionnés."),
    'back-projects': biomeText("Revenir au catalogue sans supprimer le projet ouvert."),
    'reload': biomeText("Recharger le projet depuis son dossier. Enregistrez vos modifications en cours avant de continuer."),
    'edit-info': biomeText("Corriger le titre, l’utilisateur, le groupe ou les dates du projet."),
    'edit-framing': biomeText("Définir l’objectif, le livrable, le statut, l’intervention et les catégories scientifiques."),
    'delete-project': biomeText("Préparer le retrait du projet vers la corbeille BIOME. Une confirmation sera demandée."),
    'info-date-suggest': biomeText("Proposer une date à partir des informations disponibles ; vérifiez-la avant d’enregistrer."),
    'info-save': biomeText("Enregistrer les informations corrigées dans le dossier du projet."),
    'info-cancel': biomeText("Fermer les informations sans enregistrer les changements saisis."),
    'framing-save': biomeText("Enregistrer le cadrage et actualiser la synthèse du projet."),
    'framing-cancel': biomeText("Fermer le cadrage sans enregistrer les changements saisis."),
    'tab-notebook': biomeText("Consulter les notes, les essais et les échanges ; saisir le temps de travail."),
    'tab-files': biomeText("Retrouver les pièces jointes, les données copiées et les emplacements externes."),
    'tab-deliveries': biomeText("Préparer une archive versionnée et retrouver les livraisons déjà produites."),
    'manual-time-cancel': biomeText("Fermer la saisie autonome sans enregistrer la durée."),
    'compose': biomeText("Ajouter une note, un essai, une réunion, un échange ou une décision au cahier."),
    'import-open': biomeText("Préparer une entrée à partir d’un message Outlook, d’un email ou d’un texte."),
    'clear-search': biomeText("Effacer la recherche et les filtres pour afficher tout le cahier."),
    'import-preview': biomeText("Lire le message sélectionné et préparer une entrée à relire avant enregistrement."),
    'import-cancel': biomeText("Fermer la préparation de l’échange sans l’ajouter au cahier."),
    'conflict-reload': biomeText("Reprendre la version enregistrée sur disque ; votre variante reste conservée dans les fichiers de conflit."),
    'conflict-save': biomeText("Remplacer la version sur disque par votre correction, après comparaison. La version remplacée est conservée dans l’historique."),
    'save': biomeText("Enregistrer le texte, la date, le temps renseigné et les pièces jointes de cette entrée."),
    'cancel': biomeText("Fermer l’éditeur sans enregistrer les changements en cours."),
    'data-folder-create-open': biomeText("Préparer un nouveau dossier de données séparé du catalogue."),
    'data-folder-link': biomeText("Choisir un dossier existant comme emplacement des données, sans le déplacer ni le copier."),
    'data-folder-parent-pick': biomeText("Choisir l’emplacement où créer le dossier de données du projet."),
    'data-folder-create': biomeText("Créer le dossier de données à l’emplacement préparé, puis le lier à ce projet."),
    'data-folder-cancel': biomeText("Annuler la préparation du nouveau dossier de données."),
    'receive-open': biomeText("Préparer la copie d’originaux reçus vers un stockage durable, avec un reçu de vérification."),
    'receive-file': biomeText("Sélectionner un fichier source à copier. La copie ne commence pas encore."),
    'receive-folder': biomeText("Sélectionner un dossier source à copier. La copie ne commence pas encore."),
    'receive-destination-pick': biomeText("Choisir le stockage durable où copier les originaux sélectionnés."),
    'receive-preview': biomeText("Calculer le nombre de fichiers, le volume et la destination avant de copier."),
    'receive-save': biomeText("Copier les originaux, vérifier les empreintes et conserver le reçu. Les sources restent intactes."),
    'receive-cancel': biomeText("Fermer la préparation de réception sans lancer une nouvelle copie."),
    'add-dataset': biomeText("Ajouter ou corriger une référence vers un fichier ou un dossier externe."),
    'pick-file': biomeText("Sélectionner un fichier externe à référencer. Son contenu ne sera pas copié."),
    'pick-folder': biomeText("Sélectionner un dossier externe à référencer. Son contenu ne sera pas copié."),
    'dataset-save': biomeText("Enregistrer le libellé, la catégorie et l’emplacement de cette référence."),
    'dataset-cancel': biomeText("Fermer la référence sans enregistrer les changements saisis."),
    'new-delivery': biomeText("Choisir les fichiers à figer dans une nouvelle archive ZIP versionnée."),
    'catalogue-new': biomeText("Préparer une nouvelle collection de projets dans un nouveau dossier."),
    'workspace-choose': biomeText("Ouvrir un catalogue documentaire existant sans déplacer les projets."),
    'catalogue-parent-pick': biomeText("Choisir l’emplacement parent du nouveau catalogue."),
    'catalogue-create': biomeText("Créer le nouveau catalogue, puis l’utiliser comme collection active."),
    'catalogue-create-cancel': biomeText("Fermer la création sans créer de catalogue."),
    'workspace-apply': biomeText("Afficher les projets du dossier sélectionné, sans déplacer le catalogue précédent."),
    'workspace-cancel': biomeText("Conserver le catalogue actuel et annuler ce changement."),
    'relocate-pick': biomeText("Choisir où copier le catalogue documentaire. Aucune copie ne commence encore."),
    'relocate-run': biomeText("Copier le catalogue, vérifier la copie puis l’utiliser. Le catalogue source est conservé."),
    'demo-pick': biomeText("Choisir l’emplacement du catalogue fictif de démonstration."),
    'demo-install': biomeText("Installer les projets fictifs dans un catalogue séparé et l’ouvrir. Votre catalogue actuel reste dans les récents."),
    'run-diagnostics': biomeText("Vérifier la structure des projets et l’accès actuel aux fichiers ou dossiers liés."),
    'trash-reload': biomeText("Relire les projets retirés du catalogue et conservés dans la corbeille BIOME."),
    'backup-pick': biomeText("Choisir où enregistrer l’archive de sauvegarde documentaire."),
    'backup-create': biomeText("Créer et vérifier un ZIP du catalogue et des fichiers internes. Les données externes ne sont pas copiées."),
    'restore-pick-file': biomeText("Choisir l’archive ZIP à vérifier puis à restaurer."),
    'restore-pick-folder': biomeText("Choisir le dossier parent d’une nouvelle restauration, sans modifier le catalogue actif."),
    'restore-create': biomeText("Vérifier l’archive et restaurer ses fichiers dans un nouveau dossier."),
    'restore-open': biomeText("Utiliser le catalogue qui vient d’être restauré, à la place de la collection affichée."),
    'delete-project-confirm': biomeText("Déplacer le dossier documentaire vers la corbeille BIOME. Les données externes restent à leur place."),
    'delete-project-cancel': biomeText("Garder le projet dans le catalogue et fermer cette confirmation."),
    'close-image': biomeText("Fermer l’aperçu et revenir aux pièces jointes."),
    'page-help-close': biomeText("Fermer l’aide et retrouver votre écran, avec vos champs en cours de saisie."),
    'ds-clear': biomeText("Retirer tous les éléments de la sélection de livraison, sans supprimer leurs fichiers."),
    'ds-review-button': biomeText("Passer au récapitulatif pour vérifier les fichiers et les données externes avant de produire le ZIP."),
    'ds-back': biomeText("Revenir à la sélection en conservant les fichiers déjà choisis."),
    'ds-create': biomeText("Produire une nouvelle archive versionnée à partir de la sélection vérifiée."),
    'ds-image-close': biomeText("Fermer l’aperçu de l’image et revenir à la sélection."),
    'ds-rename-open': biomeText("Modifier le libellé affiché pour ce fichier dans la livraison, sans renommer le fichier source."),
    'ds-rename-save': biomeText("Conserver ce libellé pour la livraison en cours de préparation."),
    'ds-rename-cancel': biomeText("Fermer la correction du libellé sans enregistrer la nouvelle saisie."),
    'ds-preview-select': biomeText("Ajouter ou retirer ce fichier de la sélection de livraison."),
    'ds-expand': biomeText("Afficher l’image en grand pour vérifier son contenu."),
  };
  const screens = {
    projects: {title:biomeText("Retrouver et commencer un projet"), intro:biomeText("Le catalogue rassemble vos dossiers documentaires. Les filtres changent la liste affichée ; les indicateurs comptent toujours le catalogue complet."), actions:[[biomeText("Nouveau projet"),biomeText("Renseignez un titre, un utilisateur et la demande. Le projet sera créé « À cadrer », puis ouvert dans le cahier.")],['Recherche + statut',biomeText("Cherchez dans le titre, l’utilisateur ou le groupe, puis combinez avec un statut. Effacez la recherche pour élargir les résultats.")],[biomeText("Titre d’un projet"),biomeText("Ouvre son cahier. Les fichiers et les livraisons sont accessibles dans les onglets du projet.")]],note:biomeText("Actualiser relit les dossiers du catalogue. Les indicateurs « En cours » et « En validation » correspondent aux statuts enregistrés, pas à un calcul automatique d’avancement.")},
    accounting:{title:biomeText("Temps autonome et participation au bilan"),intro:biomeText("Les durées s’ajoutent à celles du cahier. Le périmètre du bilan est un choix indépendant : exclure un projet ne supprime aucune saisie."),actions:[[biomeText("Exclure ce projet"),biomeText("Cochez puis enregistrez pour le retirer de tous les bilans et exports, pour toutes les périodes. Décochez et enregistrez pour le réintégrer.")],[biomeText("Saisir du temps"),biomeText("Choisissez une date et une durée sans créer de note. Une estimation historique peut cumuler plusieurs journées ; la date choisie détermine sa place dans le bilan.")],['Corriger / retirer',biomeText("Modifiez les durées autonomes depuis leur tableau. Pour une durée liée à une note, utilisez Voir l’entrée. L’historique des corrections reste conservé.")]],note:biomeText("Ne ressaisissez pas un total qui inclut déjà les séances du cahier. Une durée absente reste inconnue ; un zéro saisi est une donnée explicite. Les estimations restent identifiables dans les bilans.")},
    create:{title:biomeText("Créer le dossier du projet"),intro:biomeText("Trois informations suffisent pour commencer : titre, utilisateur et demande initiale. Le cadrage pourra être complété ensuite."),actions:[[biomeText("Importer une demande"),biomeText("Les champs explicitement nommés d’un message peuvent préremplir les champs vides. Vérifiez toujours les valeurs proposées.")],[biomeText("Dossier des originaux"),biomeText("Lie l’emplacement des images sans les copier. Ce choix peut attendre si les images ne sont pas encore disponibles.")],[biomeText("Créer et ouvrir"),biomeText("Crée le dossier documentaire et conserve la demande dans le nouveau cahier.")]],note:biomeText("L’email et le groupe sont facultatifs. Un mail libre ne permet pas de déduire automatiquement toutes les coordonnées.")},
    notebook:{title:biomeText("Tenir le cahier du projet"),intro:biomeText("Retrouvez les événements passés dans le cahier et ce qu’il reste à faire dans les repères du projet."),actions:[[biomeText("Ajouter une entrée"),biomeText("Notez un événement daté avec, si utile, sa durée en heures et minutes.")],[biomeText("Importer un échange"),biomeText("Prépare une entrée à partir d’un message ou d’un texte. Relisez le contenu avant de l’enregistrer.")],[biomeText("Filtrer par tag"),biomeText("Cliquez sur une pastille pour retrouver les entrées qui portent ce tag. « Effacer » remet à zéro la recherche et les filtres.")],[biomeText("Prochaine étape et notes épinglées"),biomeText("La prochaine étape reprend le champ du cadrage. Épinglez les informations à garder sous les yeux quand vous revenez sur le projet.")]],note:biomeText("Les durées renseignées alimentent le bilan à la date de la séance. Laissez les deux champs vides si la durée est inconnue.")},
    exchange:{title:biomeText("Conserver un échange dans le cahier"),intro:biomeText("Importez un message Outlook, un email ou un texte pour préparer une entrée relisible et datée."),actions:[[biomeText("Choisir le message"),biomeText("Sélectionnez le fichier ou collez le texte reçu.")],[biomeText("Préparer l’entrée"),biomeText("Lit le contenu et le place dans l’éditeur, pour vérifier le texte, le type et la date.")],[biomeText("Enregistrer ensuite"),biomeText("La préparation seule ne crée pas d’entrée. Relisez et enregistrez depuis l’éditeur du cahier.")]],note:biomeText("Le message original peut contenir des informations personnelles. Vérifiez le texte et les pièces jointes avant de les conserver dans le projet.")},
    entry:{title:biomeText("Enregistrer une entrée du cahier"),intro:biomeText("Cette entrée décrit un événement précis. Sa date détermine la période à laquelle le temps de travail est comptabilisé."),actions:[[biomeText("Mettre en forme"),biomeText("Utilisez la barre au-dessus de la note. La mise en forme s’affiche directement pendant la saisie.")],[biomeText("Heures et minutes"),biomeText("Saisissez le temps humain estimé. Laissez les deux champs vides si la durée est inconnue.")],[biomeText("Tags et pièces jointes"),biomeText("Séparez les tags par des virgules. Les fichiers sélectionnés seront copiés dans le dossier documentaire lors de l’enregistrement.")]],note:biomeText("Enregistrer conserve le texte et les métadonnées. Si la note a changé depuis son ouverture, BIOME présente les deux versions pour comparaison.")},
    files:{title:biomeText("Distinguer fichiers et données"),intro:biomeText("Une pièce jointe est conservée dans le projet. Une référence indique où trouver des données externes, sans en copier le contenu."),actions:[[biomeText("Dossier de données"),biomeText("Crée ou lie le dossier séparé contenant les images du projet. Lier un dossier ne le déplace pas.")],[biomeText("Recevoir les originaux"),biomeText("Prépare une copie des fichiers reçus. Vérifiez source, destination et volume avant de copier ; les sources restent intactes.")],[biomeText("Ajouter des données"),biomeText("Enregistre une référence et sa catégorie. Pour conserver une copie, utilisez la réception ou une pièce jointe du cahier.")]],note:biomeText("La sauvegarde du catalogue inclut les fichiers internes. Les données conservées sur un autre stockage doivent être sauvegardées séparément.")},
    receive:{title:biomeText("Préparer une copie vérifiée"),intro:biomeText("La réception conserve les originaux sur le stockage choisi, avec un reçu permettant de retrouver les fichiers copiés."),actions:[['Source',biomeText("Sélectionnez le fichier ou dossier reçu. La source n’est pas supprimée.")],['Destination',biomeText("Choisissez l’emplacement durable. « Préparer la réception » affiche le nombre de fichiers et le volume à copier.")],[biomeText("Copier et conserver"),biomeText("Lance la copie puis vérifie les empreintes. Attendez le résultat avant de considérer les données comme reçues.")]],note:biomeText("Une référence externe n’est pas une copie de sécurité. Les originaux qui restent hors du catalogue demandent une sauvegarde distincte.")},
    dataset:{title:biomeText("Ajouter une référence externe"),intro:biomeText("Cette fiche décrit un emplacement ; elle ne transfère pas les données dans BIOME."),actions:[[biomeText("Fichier ou dossier"),biomeText("Choisissez un emplacement accessible depuis cet ordinateur.")],[biomeText("Libellé et catégorie"),biomeText("Expliquez le rôle des données pour les retrouver dans le tableau.")],[biomeText("Enregistrer"),biomeText("Conserve la référence dans le projet. Les fichiers sources restent à leur emplacement actuel.")]],note:biomeText("Sur un stockage réseau, l’accès peut dépendre du VPN et des droits. Une référence enregistrée ne garantit pas que le stockage sera disponible plus tard.")},
    datafolder:{title:biomeText("Créer un dossier de données"),intro:biomeText("Ce dossier est destiné aux images et aux résultats volumineux, séparément du catalogue documentaire."),actions:[[biomeText("Dossier parent"),biomeText("Choisissez le stockage qui accueillera le dossier de données.")],[biomeText("Préparation"),biomeText("Vérifiez le nom et le chemin proposés avant de créer le dossier.")],[biomeText("Créer et lier"),biomeText("Crée le dossier puis enregistre son emplacement dans ce projet.")]],note:biomeText("Cette opération ne déplace pas automatiquement les images déjà présentes ailleurs. Utilisez la réception des originaux pour copier les fichiers reçus.")},
    deliveries:{title:biomeText("Figer une version à transmettre"),intro:biomeText("Une livraison conserve une sélection précise de fichiers dans une archive versionnée. Les corrections ultérieures du cahier ne la réécrivent pas."),actions:[[biomeText("Préparer une livraison"),biomeText("Ouvre la sélection des fichiers à inclure. Filtrez les éléments, puis vérifiez la sélection conservée.")],[biomeText("Données externes"),biomeText("Leur inclusion est facultative. Le volume peut être important ; vérifiez les emplacements et les fichiers sélectionnés.")],[biomeText("Archive produite"),biomeText("Le ZIP contient les fichiers choisis, une synthèse, un manifeste et des empreintes de contrôle.")]],note:biomeText("Pour transmettre des fichiers corrigés, produisez une nouvelle livraison. La précédente reste une trace de ce qui a été livré à cette date.")},
    framing:{title:biomeText("Définir le travail attendu"),intro:biomeText("Le cadrage relie la demande aux prochaines étapes. Il peut être complété au fil des échanges, sans remplir tous les champs dès le départ."),actions:[[biomeText("Objectif et livrable"),biomeText("Décrivez la question à traiter et ce qui devra être remis.")],[biomeText("Statut et prochaine étape"),biomeText("Indiquez où en est le projet et ce qui doit suivre. Le statut est un choix enregistré, pas une estimation automatique.")],[biomeText("Intervention et catégories"),biomeText("Précisent le type de travail, les logiciels, les modalités et les thématiques utilisés pour les filtres et le bilan.")]],note:biomeText("Enregistrer actualise la synthèse du projet. Les catégories scientifiques comptent des projets dans le bilan ; elles ne répartissent pas automatiquement les heures entre catégories.")},
    info:{title:biomeText("Corriger les informations du projet"),intro:biomeText("Ces champs identifient le projet et ses interlocuteurs. Ils sont distincts du cadrage scientifique et des séances de travail."),actions:[[biomeText("Titre et utilisateur"),biomeText("Corrigez les informations affichées dans le catalogue et l’en-tête du projet.")],[biomeText("Groupe et email"),biomeText("Complétez les coordonnées si elles sont connues.")],[biomeText("Dates du projet"),biomeText("Vérifiez les dates proposées avant d’enregistrer ; elles ne remplacent pas les dates des séances du cahier.")]],note:biomeText("Les heures du bilan restent calculées aux dates des séances. Modifier une date de projet ne déplace pas toutes ses heures vers cette date.")},
    contacts:{title:biomeText("Maintenir l’annuaire et les catégories"),intro:biomeText("Les utilisateurs et groupes sont proposés lors de la création et de la correction des projets. Ce ne sont pas des comptes d’accès à BIOME."),actions:[['Ajouter / modifier',biomeText("Crée ou corrige une fiche de utilisateur ou de groupe. Les corrections sont historisées.")],[biomeText("Supprimer"),biomeText("Prépare le retrait d’une fiche. Si des projets l’utilisent, l’écran demande de traiter leur réattribution.")],[biomeText("Catégories"),biomeText("Gérez les valeurs proposées pour les logiciels, les modalités et les thématiques. Une valeur masquée n’est plus proposée.")]],note:biomeText("Vérifiez la fiche existante avant d’en créer une autre avec un nom proche. Les catégories décrivent les projets, pas des résultats de mesure.")},
    report:{title:biomeText("Lire le bilan d’activité"),intro:biomeText("Le bilan retient les projets avec une activité dans la période et non exclus volontairement. Les données manquantes sont écartées du seul calcul concerné."),actions:[[biomeText("Période et filtres"),biomeText("Choisissez l’intervalle à analyser, puis actualisez le bilan.")],[biomeText("Heures et répartition"),biomeText("Le temps vient des minutes saisies dans le cahier, à la date de chaque séance. Groupes et interventions répartissent ce temps.")],[biomeText("Catégories et export"),biomeText("Logiciels, modalités et thématiques comptent des projets. Les tableaux détaillent les valeurs ; l’export conserve la période et les données.")]],note:biomeText("Le bloc Périmètre distingue les projets exclus, les durées inconnues et les zéros saisis. Les estimations sont identifiées. Pour exclure un projet atypique ou le réintégrer, ouvrez son volet Temps & bilan.")},
    catalogue:{title:biomeText("Gérer la collection documentaire"),intro:biomeText("Le catalogue contient les dossiers des projets et les listes communes. Les images originales peuvent rester sur un autre stockage."),actions:[[biomeText("Créer / ouvrir"),biomeText("Change la collection affichée. Les catalogues récents permettent de retrouver les emplacements précédents.")],['Sauvegarder / restaurer',biomeText("La sauvegarde copie les fichiers internes dans un ZIP vérifié. La restauration crée un nouveau dossier, puis propose de l’utiliser.")],[biomeText("Diagnostic et corbeille"),biomeText("Vérifiez la structure et les accès ; retrouvez les projets retirés dans la corbeille BIOME.")]],note:biomeText("Les références externes sont conservées dans la sauvegarde, mais pas les données auxquelles elles mènent. Un accès réussi ne certifie pas l’intégrité scientifique des images.")}
  };
  const dialog = document.querySelector('#page-help-dialog');
  const trigger = document.querySelector('#context-help');
  const tooltip = document.querySelector('#action-tooltip');
  const visible = selector => { const element = document.querySelector(selector); return element && element.getClientRects().length > 0; };
  screens.settings = {
    title: biomeText("Personnaliser BIOME"),
    intro: biomeText("Les paramètres s’appliquent à cette installation."),
    actions: [[biomeText("Thème"), biomeText("Choisissez Pandora ou Graphite. Le choix est enregistré automatiquement.")],
      [biomeText("À propos"), biomeText("Consultez la version installée et les notes de publication.")]],
    note: biomeText('La langue de l’interface est enregistrée pour cette installation.'),
  };

  function currentHelp() {
    if (document.body.dataset.space === 'settings') return 'settings';
    if (visible('#new-project-form')) return screens.create;
    if (visible('#project-workspace')) {
      if(visible('#manual-time-form') || visible('#project-accounting[open] #report-scope-form')) return screens.accounting;
      for (const [selector, key] of [['#import-form','exchange'],['#info-form','info'],['#framing-form','framing'],['#receive-form','receive'],['#dataset-form','dataset'],['#data-folder-form','datafolder'],['#form','entry']]) if (visible(selector)) return screens[key];
      return screens[({files:'files',deliveries:'deliveries'})[document.body.dataset.projectView] || 'notebook'];
    }
    return screens[({contacts:'contacts',report:'report',maintenance:'catalogue'})[document.body.dataset.space] || 'projects'];
  }
  trigger.addEventListener('click', () => {
    hideTooltip();
    const screen = currentHelp();
    document.querySelector('#page-help-title').textContent = screen.title;
    document.querySelector('#page-help-intro').textContent = screen.intro;
    const actions = document.querySelector('#page-help-actions');
    actions.replaceChildren();
    for (const [label, detail] of screen.actions) {
      const row = document.createElement('div'); row.className = 'help-action';
      const name = document.createElement('strong'); name.textContent = label;
      const text = document.createElement('p'); text.textContent = detail;
      row.append(name, text); actions.append(row);
    }
    document.querySelector('#page-help-note').textContent = screen.note;
    dialog.showModal();
  });
  document.querySelector('#page-help-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => { hideTooltip(); trigger.focus({preventScroll:true}); });
  dialog.addEventListener('click', event => { const bounds = dialog.getBoundingClientRect(); if (event.target === dialog && (event.clientX < bounds.left || event.clientX > bounds.right || event.clientY < bounds.top || event.clientY > bounds.bottom)) dialog.close(); });

  function description(button) {
    if (button.dataset.tooltip) return button.dataset.tooltip;
    if (descriptions[button.id]) return descriptions[button.id];
    if (button.classList.contains('project-link')) return biomeText("Ouvrir le cahier de « ")+button.textContent.trim()+' ».';
    if (button.classList.contains('recent-catalogue')) return biomeText("Ouvrir ce catalogue sans déplacer la collection actuelle.");
    const label = button.getAttribute('aria-label') || button.textContent.trim() || button.title;
    if (button.classList.contains('sort-heading')) return label+'. Cliquez à nouveau pour inverser l’ordre.';
    if (button.classList.contains('remove')) return biomeText("Retirer ce fichier de la sélection à joindre. Le fichier source reste intact.");
    if (/recevoir des images/i.test(label)) return biomeText("Préparer une réception d’originaux vers le dossier 01_raw de ce projet.");
    if (/ouvrir le dossier/i.test(label)) return biomeText("Ouvrir ce dossier dans l’explorateur de fichiers de cet ordinateur.");
    if (/modifier.*entrée/i.test(label)) return biomeText("Reprendre le texte et les métadonnées de cette entrée ; la correction sera conservée dans l’historique.");
    if (/annuler/i.test(label)) return biomeText("Fermer cette préparation sans enregistrer les changements saisis.");
    if (/supprimer|retirer/i.test(label)) return biomeText("Préparer le retrait de cet élément. Vérifiez sa portée avant de confirmer.");
    if (/modifier/i.test(label)) return biomeText("Ouvrir les informations de cet élément pour les corriger.");
    if (/restaurer/i.test(label)) return biomeText("Replacer ce projet de la corbeille BIOME dans le catalogue actif.");
    if (/enregistrer/i.test(label)) return biomeText("Enregistrer les informations saisies dans ce panneau.");
    if (/télécharger/i.test(label)) return biomeText("Télécharger une copie du fichier conservé dans le projet.");
    if (/export|pdf/i.test(label)) return biomeText("Produire le document à partir de la période et des données affichées.");
    if (/cahier/i.test(label)) return biomeText("Retrouver dans le cahier l’entrée associée à ce fichier.");
    if (/ouvrir|afficher|voir/i.test(label)) return biomeText("Afficher cet élément pour le consulter.");
    if (/fermer/i.test(label)) return biomeText("Fermer ce panneau et revenir à l’écran précédent.");
    if (/sélectionner|cocher/i.test(label)) return biomeText("Mettre à jour les fichiers sélectionnés pour cette livraison.");
    return label ? 'Action : '+label.replace(/[.…]+$/,'')+'.' : biomeText("Consulter ou modifier cet élément.");
  }
  let activeButton = null, timer = null, closeTimer = null;
  function hideTooltip() {
    clearTimeout(timer); clearTimeout(closeTimer);
    tooltip.hidden = true;
    if (activeButton) {
      const ids=(activeButton.getAttribute('aria-describedby') || '').split(/\s+/).filter(id=>id && id!==tooltip.id);
      if(ids.length) activeButton.setAttribute('aria-describedby',ids.join(' ')); else activeButton.removeAttribute('aria-describedby');
    }
    activeButton=null;
  }
  function positionTooltip() {
    if (!activeButton || tooltip.hidden) return;
    const box=activeButton.getBoundingClientRect(), tip=tooltip.getBoundingClientRect();
    const left=Math.max(10,Math.min(innerWidth-tip.width-10,box.left+(box.width-tip.width)/2));
    const above=box.top-tip.height-8;
    const top=above>=10?above:Math.min(innerHeight-tip.height-10,box.bottom+8);
    tooltip.style.left=left+'px';tooltip.style.top=Math.max(10,top)+'px';
  }
  function showTooltip(button, delay) {
    if (button.closest('#ollama-result')) { hideTooltip(); return; }
    if (activeButton===button && !tooltip.hidden) { clearTimeout(closeTimer); return; }
    hideTooltip(); activeButton=button;
    const text=description(button);
    // Avoid native title popups competing with the accessible tooltip.
    if(button.hasAttribute('title')) button.removeAttribute('title');
    timer=setTimeout(()=>{
      if(!button.isConnected || !button.getClientRects().length) { hideTooltip(); return; }
      (button.closest('dialog[open]') || document.body).append(tooltip);
      tooltip.textContent=text;tooltip.style.left='0px';tooltip.style.top='0px';tooltip.hidden=false;
      const ids=new Set((button.getAttribute('aria-describedby')||'').split(/\s+/).filter(Boolean));ids.add(tooltip.id);button.setAttribute('aria-describedby',[...ids].join(' '));
      positionTooltip();
    }, delay);
  }
  function scheduleClose() { clearTimeout(closeTimer); closeTimer=setTimeout(()=>{ if(activeButton && (activeButton.matches(':hover') || document.activeElement===activeButton || tooltip.matches(':hover'))) return; hideTooltip(); },120); }
  document.addEventListener('pointerover', event=>{if(event.pointerType==='touch')return;const button=event.target.closest('button, a[download]');if(button)showTooltip(button,450);});
  document.addEventListener('pointerout', event=>{if(event.target.closest('button, a[download]'))scheduleClose();});
  document.addEventListener('focusin',event=>{const button=event.target.closest('button, a[download]');if(button && button.matches(':focus-visible'))showTooltip(button,250);});
  document.addEventListener('focusout',event=>{if(event.target.closest('button, a[download]'))scheduleClose();});
  tooltip.addEventListener('pointerenter',()=>clearTimeout(closeTimer));tooltip.addEventListener('pointerleave',scheduleClose);
  document.addEventListener('keydown',event=>{if(event.key==='Escape' && !tooltip.hidden){hideTooltip();event.preventDefault();event.stopPropagation();}},true);
  document.addEventListener('click',()=>hideTooltip());
  addEventListener('scroll',()=>hideTooltip(),true);addEventListener('resize',()=>hideTooltip());
})();
