# BIOME-next — illustrated user guide

3.0.0-alpha.21 · Windows x64 · December 7, 2026

BIOME-next continues [BIOME 2.x](https://github.com/UniversalBuilder/BIOME) with a redesigned, folder-based architecture. Development continues in this repository. Choose French or English in Settings and reload the page. BIOME remembers the interface language for this installation. This guide also references some French control names. A [detailed French guide](guide-utilisateur.fr.md) is also available.

Since alpha.3, message imports accept 50 MB and individual illustrations 10 MB; some alpha.2 screenshots still show older limits. Each entry accepts 100 MB total and image extraction is capped at 50 MB.

All screenshots show the real application with fictional identities, generated images and example time records. They contain no research or personal project data.

## Interface and contextual help

The alpha.12 Pandora palette uses vivid accents for actions, labelled statuses, notebook types and report categories, with a blue-violet/cyan background. Colours do not change the recorded data or report calculations.

The sidebar keeps Projects, Contacts, Activity report and Catalogue in a consistent place. On small windows it becomes compact navigation. The catalogue cards count all projects, regardless of the current search filter.

Hover over an action, or focus it with the keyboard, to read its tooltip. Press Escape to dismiss the tooltip. The discreet **?** in the top bar opens guidance for the current screen or editor. Close it with the cross or Escape to continue with the same project, tab and unsaved fields. Fonts and help work offline.

![Refined catalogue navigation and typography](images/03-projects.jpg)

![Short help dialog for the active screen](images/28-contextual-help.jpg)

![Action tooltip explaining what the button does](images/29-action-tooltip.jpg)

The principal workspace screenshots were refreshed for alpha.12. Some detailed workflow captures retain earlier styling; their control names and documented actions remain applicable.


## Independent time and report scope

Inside a project, **Temps & bilan** provides a reversible exclusion from all report indicators and dated time records without notebook entries. Independent time is added to notebook time; historical estimates remain labelled and belong to their chosen attachment date. Unknown time is not recorded as zero. Missing groups, contacts and categories are omitted only from calculations requiring those fields. Reports and exports explain the included and excluded populations.

![Project controls for independent time and report exclusions](images/30-project-time-scope.jpg)

![Report scope, unknown durations and explicit zeros](images/31-report-population.jpg)

## Workflow and storage

**Request → project → retained originals → scope → notebook and experiments → delivery → activity report.**

A short consultation may need just images, a note, time spent and the final answer. Training can add documented trials and a tutorial. Development adds script versions and instructions. A full analysis can reference large datasets and deliver outputs for the researcher to interpret.

| Item | What it stores |
| --- | --- |
| Catalogue | Project records, notebook, directory, scripts, small attachments, receipts, trash and delivery snapshots |
| Separate original-data folder | Images and large files on a local disk, external drive or NAS |
| Delivery ZIP | A frozen copy of explicitly selected material and project context |
| Local application settings | Last catalogue, logs and state in `%LOCALAPPDATA%/BIOME` |

Back up original data separately from the catalogue. Referencing a folder does not copy its contents.

## 1. Install and start

Download `BIOME-Windows-portable-3.0.0-alpha.21.zip` from the [release](https://github.com/UniversalBuilder/BIOME-next/releases/tag/v3.0.0-alpha.21), extract the entire archive and launch `BIOME/BIOME.exe`. Keep `_internal` beside the executable. No separate Python installation is needed. Chrome or Edge provides the dedicated application window. This preview is unsigned.

On first launch, create a catalogue, open an existing one or install the demo. Subsequent launches remember the selected catalogue. Close the last dedicated window to quit BIOME.

![First launch and storage model](images/01-first-launch.jpg)

## 2. Choose a catalogue or install the demo

On first launch, select **Try the guided demo**. The yellow panel invites you to create a fictional group and user. Select the user’s primary group, then check that BIOME uses it in the practice project.

Continue in a prepared project with a sample image. Write an entry, find it by date on the **Timeline**, then choose what to share in **Deliveries**. For example, tick your entry and the image. BIOME bundles them into a ZIP you can share. Extract it and open `README.html` in your browser to see what it contains. The tour works without Ollama.

You can pause the tour and resume it from **Projects** in the demo catalogue. To start again from the first step, open **Settings**, then select **Getting started → Replay the guided demo**. Find your regular workspace under **Catalogue → Recent catalogues**.

In **Catalogue**, **Créer un catalogue…** asks for a name and parent folder and creates a new subfolder without overwriting an existing one. **Ouvrir un catalogue…** opens a recognized catalogue. **Catalogues récents** returns to a previous one.

**Essayer BIOME avec une démo** installs three fictional projects: advice, Fiji macro development and synthetic image analysis. `BIOME-Demo/Catalogue` and `BIOME-Demo/Originals` remain separate. An existing demo installation is never overwritten; choose another destination for another copy.

![Create a named catalogue](images/02-create-catalogue.jpg)

## 3. Find projects

**Projets** supports search by title, contact or group and filtering by status. Click column headers to sort by project, group/contact, status, creation or last activity; click again to reverse the order. Unknown dates remain unknown. Open a project by clicking its title.

![Search, filter and sortable project list](images/03-projects.jpg)

## 4. Create and correct a project

**Nouveau projet** requires a title, contact and initial request. Email and the separate original-data folder are optional. Specify a group when entering a new contact here. Reuse directory suggestions to avoid spelling variants. The project starts at **À cadrer** and retains the initial request as a notebook entry.

![Project creation](images/04-new-project.jpg)

### Start from a PDF form

1. In **New project**, download the blank French or English form and send it to the requester.
2. The requester fills it in using a PDF reader, saves the file and sends you that copy (up to 5 MB). Printing to PDF can remove the fields BIOME reads.
3. Select the returned file and choose **Fill in project from PDF**. A running example about counting nuclei guides the requester from the initial question to validation. Review the suggested answers, including measurements, data characteristics, software, expected output and next steps. They are saved in the **Project scope**. BIOME uses the primary group of a recognized user and flags collaborators without a unique email match.
4. Create the project. The completed PDF is attached to the first notebook entry and listed under **Files**. If you have yet to link an existing data folder, BIOME offers to create one where you choose. You can also do this later from **Files**.

### Import a request from email or text

Import `.msg`, `.eml`, `.txt` or paste form answers with labels such as `Project title`, `Contact Email` and `Research group`. Fields you entered are preserved. For free-form email, BIOME retains the text for you to review and enter the project details.

![Structured request import](images/05-request-import.jpg)

**Modifier les informations** corrects title, contact, email and group. Lists and activity reports reflect the correction; the folder name, original request and previously created deliveries remain unchanged.

![Editable project information](images/20-edit-project.jpg)

## 5. Record the agreed scope

**Modifier le cadrage** stores status, main intervention, objective, expected deliverable and next step. Validation criteria, software, imaging modalities and analysis topics are optional. The next step is the current reminder; dated experiments and decisions belong in the notebook.

![Project scope](images/07-framing.jpg)

## 6. Notebook, time and imported exchanges

Use **Filters** to narrow notebook entries by type or tag. Open **Project notes and next step** to find the next step, pinned notes and the project goal. **Project actions → Refresh** reloads the project files.

**Cahier** has dated work notes, experiments, meetings, exchanges and decisions. Search includes text, tags, filenames and captions. Click a tag chip to filter the notebook. **Modifier** edits an entry; **Actualiser** rereads project files.

![Notebook and attachments](images/06-notebook.jpg)

The notebook shows **Prochaine étape** (the next step from project framing) and **Notes épinglées** (project reminders).

**Ajouter une entrée** records the type, activity date and time, note, optional estimated work duration in hours and minutes, tags and small attachments. The toolbar applies bold, italic, inline code and lists directly as you edit, and provides undo and redo. Enter time once per session even if several notes describe it. Leave it empty when unknown or already counted; missing time does not mean no work. Attachments are limited to 100 files, 10 MB each (50 MB for a message or text file) and 100 MB total; use **Fichiers** for large data.

![Entry and human time](images/08-entry-and-time.jpg)

**Importer un échange** prepares an entry for review from `.msg`, `.eml`, `.txt` or pasted text. Outlook `.msg` can retain the original message and extract illustrations subject to content and size limits. Attachments inside `.eml` remain in the source message. Review date, text and files before saving.

![Exchange import](images/21-import-exchange.jpg)

Saved Markdown notes can be edited externally. Refresh to read those changes. If the file changes after opening its BIOME edit form, conflict protection prevents silently overwriting the intervening version. Merely opening a file in VS Code does not change or lock it.

## 7. Files, originals and scripts

**Fichiers** separates linked/retained datasets from notebook attachments. **Ajouter des données** records a location and purpose without copying data. Expand **Voir le chemin**, open its containing folder, or edit the reference. Image attachments can be enlarged; download attachments or use **Voir dans le cahier** to find their original entry.

![Linked data and notebook files](images/09-files.jpg)

**Recevoir un fichier ou un dossier…** prepares a verified copy of downloaded originals into durable storage separate from the catalogue. Select the source, name the dataset, prepare the receipt and choose the destination. BIOME verifies copied content by hashes, keeps a provenance receipt and preserves the source. New catalogues keep original-data storage separate.

### Create and open a project data folder

In **Fichiers → Dossier de données du projet**, choose **Créer le dossier du projet…**, select or paste an existing parent folder outside the catalogue, and check the proposed name. The name combines the project creation date, group, contact, title and a short identifier; it can be shortened. Confirm **Créer et lier ce dossier**.

BIOME creates `01_raw` for unchanged originals, `02_processed` for intermediate/transformed images, `03_results` for analysis outputs, and a bilingual `README.txt` identifying the project without BIOME. Existing folders are never overwritten. To reuse a folder, choose **Lier un emplacement existant…** instead; its contents and organization remain unchanged.

Use **Ouvrir le dossier du projet** or **Ouvrir 01_raw** for direct Explorer access. **Recevoir des images dans 01_raw** prefills the verified-copy destination. Each reception creates a separate subfolder and preserves the downloaded source. You can also deposit originals manually in `01_raw`; manually deposited files do not have a BIOME copy receipt. Link processed data or results separately when you want them available as delivery choices.

The catalogue retains notes, attachments and delivery snapshots. These external data folders are not included in catalogue backups; back them up separately. Renaming the project later does not rename or move the external folder.

![Project data folder and direct actions](images/26-project-data-folder.jpg)

![Verified original-data receipt](images/11-receive-originals.jpg)

For scripts, choose **Version de script / pipeline** when attaching a file. The pencil action later edits the version label and caption, for example `v3 — median filter added`. It changes metadata, not the original filename or script content. Attach a new file for a new script version. This complements, rather than implements, Git source versioning.

![Edit version label and caption](images/10-file-caption.jpg)

## 8. Deliver a frozen result

**Livraisons → Préparer une livraison** selects files and a recipient message. For linked datasets explicitly choose to omit them, mention their path or copy their contents into the ZIP. A local path may not be accessible to the recipient. Large included data requires disk space and time.

Each ZIP freezes the chosen content and project context. Later edits do not rewrite past deliveries. Download and send the ZIP using your usual channel; BIOME does not send it automatically. Create another numbered delivery for a correction.

Contents are grouped by notebook entry, with their date, original filename, caption and version. Click a row to preview it; check its checkbox to include it. Search and type filters preserve your selection. Images can be enlarged; scripts and messages have text previews. Source messages and technical archives are separate and included only when explicitly checked.

**Modifier le libellé** changes the display label for this delivery only. Source filenames and notebook metadata remain unchanged. Use **Vérifier la livraison** to review the selected documents and linked-data choices, then write the recipient message and create the ZIP. If a file changed since selection, refresh the project and review it again. The project context and history are included automatically; unselected notebook content is not.

![Grouped selection and script preview](images/24-delivery-selection.jpg)

![Review before creating the ZIP](images/25-delivery-review.jpg)

![Delivery history](images/12-deliveries.jpg)

## 9. Contacts and shared categories

In **Users**, click a name to edit its record. A group can exist without members. In a contact record, choose their **Primary group**. From a group record, **Add or move a user** assigns a contact who is already in the directory.

BIOME uses existing project records when they identify a single group for a contact. If several groups are possible, the contact record shows **Group to review**. A single existing directory affiliation takes precedence.

When you create or edit a project, choose the **Primary user**. BIOME automatically uses their group. Add participants under **Other project users**. To change an affiliation, open the user’s directory record. Saved projects keep their group until you select a primary user again.

![Shared contact directory](images/14-contacts.jpg)

Expand **Listes du cadrage** to maintain software, imaging modalities and topics. Renaming updates associated scopes while retaining history; hiding a value removes it from future choices without removing it from existing projects.

![Reusable scope categories](images/15-vocabularies.jpg)

## 10. Read and export activity

**Bilan** accepts a year or inclusive date range. It shows recorded human time, projects with activity, groups and contacts, a timeline and group/intervention charts. Expand category distributions and tables as needed. **Exporter le bilan (ZIP)** includes the dedicated-layout PDF and detailed tabular exports, without browser-print layout.

Time follows session dates. Statuses and categories are current values, not historical snapshots. Missing records do not imply no work. Projects can have multiple software/topics; those counts are not exclusive hour allocations. Undated legacy totals remain separate.

![Activity report with fictional data](images/16-activity-report.jpg)

## 11. Check files and access

**Catalogue → Vérifier les dossiers et les accès** checks project metadata, session dates/durations, notebook and attachment links, recorded deliveries and external-location access. It considers all registered locations with progress feedback.

Accessible means a file is present/readable or a folder can be listed. Missing, denied or timed-out locations require checking the path, disk, network or VPN. This read-only control does not validate scientific content, scan every external file for integrity or replace backups.

![Checks on the demo catalogue](images/18-checks.jpg)

## 12. Recoverable project removal

**Supprimer le projet…** asks for confirmation and moves its documentary folder to BIOME trash. External files stay in place. Restore through **Catalogue → Corbeille des projets → Restaurer**; an existing project is not overwritten. This preview has no permanent-purge command.

![Recoverable removal confirmation](images/22-remove-project.jpg)

![Restore from BIOME trash](images/23-restore-project.jpg)

## 13. Backup, restore and relocate

**Créer une sauvegarde** writes a verified catalogue backup outside the catalogue, including documents, attachments, deliveries and directory. Avoid external edits during copying. Original data requires a separate backup.

**Restaurer une sauvegarde** validates the ZIP and creates a new folder at the selected destination, preserving the current catalogue.

**Déplacer ce catalogue** copies and verifies the catalogue, then switches to the new location. The previous copy remains as a safety copy; subsequent changes are independent. Check the active path before working. External original data stays at its existing location.

![Relocation, backup and restore](images/19-backup-and-move.jpg)

## Legacy data and feedback

The folder-based redesign is not a drop-in replacement for the legacy React/SQLite/Tauri data format. This release does not include a universal BIOME 2.x database migration. Preserve old data and backups; historical recovery needs separate review.

When reporting a problem, include version, steps and expected result using a fictional example. Do not upload real catalogues, research images, private emails or credentials. Development and issues belong in [BIOME-next](https://github.com/UniversalBuilder/BIOME-next).

## Alpha 6: project list and report coverage

The project list now has separate sortable **Groupe / laboratoire** and **Contact** columns. Group labels may identify a PI, laboratory, department or facility. Existing names are preserved; brackets are not required to distinguish a group label from its contact.

Each report breakdown shows included and excluded project counts. Time by group or intervention requires both the category and recorded time. Software, modality and topic counts only require the category. Explicitly recorded zero remains valid. Projects without recorded time are available in expandable report details. Coverage is calculated among projects with documented activity in the selected period.

Total time includes all recorded sessions, even those without a category, so it can exceed a breakdown total. CSV and PDF exports use the same rules; **coverage.csv** lists inclusion and exclusion counts and reasons. Exported project details retain every project in the period.

## Alpha 7: running version and directory removal

The running version is displayed in the header. If another release is still active, close its windows, wait a few seconds, then start the new release again.

In **Users**, click **Supprimer…**. Unused records can be removed after confirmation. Linked records require a replacement of the same type; affected projects are listed first. Create a replacement beforehand if needed. **Réattribuer et supprimer** updates project identities and the contact email before removing the old record. Reports use the new attributions. Notes, deliveries and history are preserved. Trashed projects remain unchanged; restoring one may reintroduce an old record.

### Closing BIOME

Close the dedicated window with its usual close button. Closing the last BIOME window stops the application and releases its lock. If more than one BIOME window is open, the application stays active until the last one closes. An active server-side copy or save finishes before shutdown.

Refreshing a page, minimizing the window or using a different tab does not trigger shutdown. This behavior applies to the normal desktop launcher; explicitly headless/server launches remain active until stopped. The first update from an older release still requires quitting that old instance before launching this one.

### Correct project dates and incomplete historical information

In **Modifier les informations**, edit **Date du projet** and, if useful, **Dernière activité connue (facultatif)**. This works for historical imports and current projects. A 1.1 project can keep an unknown contact or group while you correct its dates. Leave a date blank to mark it as unknown.

When an original folder name or title starts with a valid date, BIOME offers **Utiliser le…**. This is a proposal requiring your confirmation; the import date is never substituted for a missing historical project date. The project list uses the confirmed date and its date column remains sortable.

The known activity date supplements incomplete history. A later documented session, receipt or framing update remains authoritative. Editing the information itself no longer makes the project recently active. These fields create neither sessions nor recorded time, so the activity report remains based on dated notebook/work records. Correct a wrong session date in the corresponding notebook entry.

Original imported metadata and the technical creation timestamp remain preserved in the correction history. Existing project/data folders and past delivery archives are unchanged. Future data-folder suggestions and delivery summaries use the corrected project date.

![Editable dates on a historical project](images/27-project-dates.jpg)
