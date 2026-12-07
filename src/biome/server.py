"""Local HTTP adapter for folder-backed BIOME workflows."""
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
import argparse, json, subprocess, uuid, threading
from urllib.parse import urlparse, parse_qs
import data_store as store
import local_ai
import project_translation
import ui_language

HERE = Path(__file__).resolve().parent

def serve(root,port,settings=None,*,state_dir=None,on_ready=None,desktop=False,startup_warning=None,catalogue_required=False,window_manager=None):
    try: store.recover(root)
    except (store.EntryConflict,store.AccountingConflict): pass  # Both versions have been preserved; do not prevent reading the project.
    token_path=(Path(state_dir) if state_dir else HERE)/'.local-session-token'
    if not token_path.exists(): store.atomic(token_path,uuid.uuid4().hex)
    token=token_path.read_text(encoding='utf-8').strip()
    initial=root
    preferences_path=(Path(settings).parent if settings else token_path.parent)/'preferences.json'
    def preferences():
        return {'theme':'pandora','language':'fr', **(store.load(preferences_path) if preferences_path.exists() else {})}
    diagnostic_jobs={}
    summary_job={}
    class Handler(BaseHTTPRequestHandler):
        def selected_project(self):
            key=parse_qs(urlparse(self.path).query).get('project',[''])[0]
            if not key: return initial
            path=store.project_catalog(initial).get(key)
            if path is None: raise ValueError('Projet introuvable dans le catalogue du prototype')
            return path

        def send(self,code,body,mime='application/json; charset=utf-8'):
            if code >= 400 and mime.startswith('application/json'):
                payload=json.loads(body)
                if isinstance(payload.get('error'),str):
                    payload['error']=ui_language.text(payload['error'],preferences()['language'])
                    body=json.dumps(payload,ensure_ascii=False)
            raw=body.encode('utf-8'); self.send_response(code)
            self.send_header('Content-Type',mime);self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(raw)
        def do_GET(self):
            try:
                route=urlparse(self.path).path
                root=self.selected_project()
                if route=='/':
                    from app_version import VERSION
                    page=(HERE/'index.html').read_text(encoding='utf-8').replace('__TOKEN__',token).replace('__APP_VERSION__',VERSION)
                    if startup_warning:
                        import html
                        page=page.replace('<main id="main-content">','<main id="main-content"><p role="status" style="padding:16px;border:1px solid #f4cf91;border-radius:8px">'+html.escape(startup_warning)+'</p>',1)
                    if desktop:
                        page=page.replace('BIOME · Prototype local','BIOME').replace('Prototype local','Application locale')
                    self.send(200,ui_language.render(page,preferences()['language']),'text/html; charset=utf-8')
                elif route=='/favicon.ico':
                    raw=(HERE/'favicon.ico').read_bytes()
                    self.send_response(200);self.send_header('Content-Type','image/x-icon');self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-cache');self.end_headers();self.wfile.write(raw)
                elif route in ['/interface.css','/interface.js','/accounting.js']:
                    filename=route[1:]
                    self.send(200,(HERE/filename).read_text(encoding='utf-8'),'text/css; charset=utf-8' if filename.endswith('.css') else 'application/javascript; charset=utf-8')
                elif route in ['/project-request-fr.pdf', '/project-request-en.pdf']:
                    from project_request_pdf import blank_form
                    filename = route[1:]
                    raw = blank_form('en' if filename.endswith('-en.pdf') else 'fr')
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/pdf')
                    self.send_header('Content-Disposition', f'attachment; filename="BIOME-{filename}"')
                    self.send_header('Content-Length', str(len(raw)))
                    self.send_header('X-Content-Type-Options', 'nosniff')
                    self.end_headers()
                    self.wfile.write(raw)
                elif route in {f'/fonts/roboto-latin-{weight}-normal.woff2' for weight in [400,500,600,700]}:
                    raw=(HERE/'fonts'/route.rsplit('/',1)[1]).read_bytes()
                    self.send_response(200);self.send_header('Content-Type','font/woff2');self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','public, max-age=86400');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(raw)
                elif route=='/project-sort.js': self.send(200,(HERE/'project_sort.js').read_text(encoding='utf-8'),'application/javascript; charset=utf-8')
                elif route in ['/delivery-selector.js','/delivery-selector.css']:
                    filename='delivery_selector.js' if route.endswith('.js') else 'delivery_selector.css'
                    self.send(200,(HERE/filename).read_text(encoding='utf-8'),'application/javascript; charset=utf-8' if route.endswith('.js') else 'text/css; charset=utf-8')
                elif route=='/api/delivery-preview':
                    from delivery_catalog import preview,image_bytes,checked_path
                    query=parse_qs(urlparse(self.path).query);relative=query.get('file',[''])[0]
                    if query.get('image',[''])[0]=='1':
                        raw,mime=image_bytes(root,relative)
                        self.send_response(200);self.send_header('Content-Type',mime);self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(raw)
                    elif query.get('download',[''])[0]=='1':
                        path,item=checked_path(root,relative)
                        from urllib.parse import quote
                        self.send_response(200);self.send_header('Content-Type','application/octet-stream');self.send_header('Content-Disposition',"attachment; filename*=UTF-8''"+quote(item['name']));self.send_header('X-Content-Type-Options','nosniff');self.end_headers()
                        with path.open('rb') as stream:
                            while chunk:=stream.read(65536):self.wfile.write(chunk)
                    else:self.send(200,json.dumps(preview(root,relative),ensure_ascii=False))
                elif route=='/api/ollama-note':
                    if self.headers.get('X-Biome-Token')!=token: return self.send(403,'{}')
                    key=parse_qs(urlparse(self.path).query).get('id',[''])[0]
                    if key!=summary_job.get('id'): return self.send(404,'{}')
                    self.send(200,json.dumps(summary_job,ensure_ascii=False))
                elif route=='/api/preferences':
                    self.send(200,json.dumps(preferences()))
                elif route=='/api/about':
                    from app_version import VERSION,CHANNEL
                    self.send(200,json.dumps({'name':'BIOME','version':VERSION,'channel':CHANNEL,'project_format':'1.1','catalogue_format':1,'ui_language':preferences()['language'],'publication_ready':False}))
                elif route=='/api/workspace':
                    from catalogues import catalogue_info
                    info=catalogue_info(initial.parent)
                    recent=store.load(settings).get('recent_catalogues',[]) if settings and Path(settings).exists() else []
                    self.send(200,json.dumps({**info,'needs_selection':catalogue_required,'recent_catalogues':recent,'example':bool(info.get('demo')) or initial.parent.resolve()==(HERE.parent/'examples').resolve()},ensure_ascii=False))
                elif route=='/api/diagnostics':
                    from diagnostics import diagnose_catalog
                    self.send(200,json.dumps(diagnose_catalog(initial.parent,check_locations=True),ensure_ascii=False))
                elif route=='/api/diagnostics-progress':
                    identifier=parse_qs(urlparse(self.path).query).get('id',[''])[0]
                    job=diagnostic_jobs.get(identifier)
                    self.send(200 if job else 404,json.dumps(job or {'error':'Contrôle introuvable.'},ensure_ascii=False))
                elif route=='/api/trash':
                    from catalogue_management import trash_contents
                    self.send(200,json.dumps(trash_contents(initial.parent),ensure_ascii=False))
                elif route=='/api/activity-report': self.send(200,json.dumps(store.activity_report(initial,**{key:parse_qs(urlparse(self.path).query).get(key,[None])[0] for key in ['year','start','end']}),ensure_ascii=False))
                elif route=='/api/activity-export':
                    report=store.activity_report(initial,**{key:parse_qs(urlparse(self.path).query).get(key,[None])[0] for key in ['year','start','end']})
                    packed=store.export_activity(report)
                    self.send_response(200);self.send_header('Content-Type','application/zip');self.send_header('Content-Disposition','attachment; filename="BIOME_activity_'+report['start']+'_'+report['end']+'.zip"');self.send_header('Content-Length',str(len(packed)));self.end_headers();self.wfile.write(packed)
                elif route=='/api/projects': self.send(200,json.dumps([store.project_overview(p,k) for k,p in store.project_catalog(initial).items()],ensure_ascii=False))
                elif route=='/api/directory':
                    records=store.directory(initial)
                    for group in records['groups']:
                        group['can_assign']=store.known_label(group['name'])
                    self.send(200,json.dumps(records,ensure_ascii=False))
                elif route=='/api/vocabularies': self.send(200,json.dumps(store.vocabularies(initial),ensure_ascii=False))
                elif route=='/api/project': self.send(200,json.dumps(store.read_project(root),ensure_ascii=False))
                elif urlparse(self.path).path=='/api/delivery':
                    did=parse_qs(urlparse(self.path).query).get('id',[''])[0]
                    records=store.load(root/'records/deliveries.json') if (root/'records/deliveries.json').exists() else []
                    item=next((d for d in records if d['id']==did),None)
                    if item is None: return self.send(404,'{}')
                    self.send_response(200);self.send_header('Content-Type','application/zip');self.send_header('Content-Disposition','attachment; filename="'+Path(item['file']).name+'"');self.end_headers()
                    with store.safe_file(root,item['file']).open('rb') as stream:
                        while chunk:=stream.read(65536): self.wfile.write(chunk)
                elif urlparse(self.path).path=='/api/file':
                    fid=parse_qs(urlparse(self.path).query).get('id',[''])[0]
                    match=next((x for x in store.load(root/'records/versions.json') if x['id']==fid),None)
                    if match is None: return self.send(404,'{}')
                    raw=store.safe_file(root,match['file']).read_bytes()
                    preview=parse_qs(urlparse(self.path).query).get('preview',[''])[0]=='1'
                    mime=None
                    if raw.startswith(b'\x89PNG\r\n\x1a\n'): mime='image/png'
                    elif raw.startswith(b'\xff\xd8\xff'): mime='image/jpeg'
                    elif raw[:6] in (b'GIF87a',b'GIF89a'): mime='image/gif'
                    elif raw[:4]==b'RIFF' and raw[8:12]==b'WEBP': mime='image/webp'
                    if preview and mime is None: return self.send(415,json.dumps({'error':'Aperçu indisponible pour ce format'}))
                    self.send_response(200);self.send_header('Content-Type',mime if preview else 'application/octet-stream')
                    self.send_header('Content-Disposition','inline' if preview else 'attachment');self.send_header('X-Content-Type-Options','nosniff')
                    self.end_headers();self.wfile.write(raw)
                else: self.send(404,'{}')
            except (ValueError,OSError) as e: self.send(400,json.dumps({'error':str(e)}))
            except Exception as e: self.send(500,json.dumps({'error':str(e)}))
        def do_POST(self):
            nonlocal initial,catalogue_required
            route=urlparse(self.path).path
            if route=='/api/shutdown' and desktop:
                if self.headers.get('X-Biome-Token')!=token: return self.send(403,'{}')
                self.send(200,'{}');threading.Thread(target=httpd.shutdown,daemon=True).start();return
            if route not in ['/api/project-language','/api/translate-project','/api/summarize-timeline','/api/ollama-models','/api/ollama-note','/api/preferences','/api/accounting','/api/open-entry-file','/api/next-step','/api/pinned-note','/api/open-window','/api/dataset-access','/api/create-data-folder','/api/open-project-data-folder','/api/directory-removal-preview','/api/directory-remove','/api/catalogue-create','/api/catalogue-open','/api/demo-install','/api/project-trash','/api/project-restore','/api/relocate-catalogue','/api/diagnostics-start','/api/entries','/api/datasets','/api/select-data','/api/deliveries','/api/import-preview','/api/projects','/api/framing','/api/project-info','/api/directory','/api/vocabularies','/api/request-preview','/api/workspace','/api/backup','/api/restore','/api/receive-preview','/api/receive-data','/api/open-dataset']: return self.send(404,'{}')
            if self.headers.get('X-Biome-Token')!=token:
                return self.send(403,json.dumps({'error':'Cette page utilise une ancienne session. Copiez votre note, puis rechargez la page.'}))
            try:
                if route=='/api/open-window':
                    if window_manager is None:raise ValueError('Cette session a été lancée sans fenêtre d’application.')
                    window_manager.open()
                    return self.send(200,json.dumps({'opened':True}))
                size=int(self.headers.get('Content-Length','0'))
                limit = 140_000_000 if route in ['/api/entries','/api/projects'] else 70_000_000 if route in ['/api/import-preview','/api/request-preview'] else 35_000_000
                if size<1 or size>limit: raise ValueError('Requête trop grande ou vide')
                data=json.loads(self.rfile.read(size))
                if route=='/api/ollama-models':
                    return self.send(200,json.dumps({'models':local_ai.models()}))
                if route=='/api/ollama-note':
                    if summary_job.get('state')=='running':
                        raise ValueError('Une génération est déjà en cours.')
                    model,text=data.get('model'),data.get('text')
                    if not isinstance(model,str) or not isinstance(text,str) or not 0<len(text.strip())<=50000:
                        raise ValueError('Sélectionnez un modèle et saisissez une note de 1 à 50 000 caractères.')
                    action=data.get('action')
                    if not isinstance(action,str) or action not in local_ai.NOTE_ACTIONS:
                        raise ValueError('Action IA inconnue.')
                    identifier=uuid.uuid4().hex
                    summary_job.clear()
                    summary_job.update(id=identifier,state='running')
                    def generate():
                        try:
                            summary_job.update(state='done',cards=local_ai.transform_note(model,action,text))
                        except Exception as error:
                            summary_job.update(state='error',error=str(error))
                    threading.Thread(target=generate,daemon=True).start()
                    return self.send(202,json.dumps({'id':identifier}))
                if route=='/api/preferences':
                    updated=preferences()
                    if 'theme' in data:
                        if data['theme'] not in ('pandora','graphite'): raise ValueError('Thème inconnu')
                        updated['theme']=data['theme']
                    if 'language' in data:
                        if data['language'] not in ('fr','en'): raise ValueError('Langue inconnue')
                        updated['language']=data['language']
                    store.write_json(preferences_path,updated)
                    return self.send(200,json.dumps(updated))
                root=self.selected_project()
                if route=='/api/project-language':
                    if not (root/'biome.json').is_file(): raise ValueError('Ouvrez un projet.')
                    project_translation.set_language(root,data.get('language'))
                    return self.send(200,json.dumps({'language':data['language']}))
                if route in ('/api/translate-project','/api/summarize-timeline'):
                    if summary_job.get('state')=='running': raise ValueError('Une génération est déjà en cours.')
                    entries=store.load(root/'records/entries.json')
                    target='timeline' if route=='/api/summarize-timeline' else project_translation.language(root)
                    model=data.get('model')
                    identifier=uuid.uuid4().hex
                    summary_job.clear()
                    summary_job.update(id=identifier,state='running',completed=0,total=len(entries),failed=0)
                    def translate_batch():
                        try:
                            project_translation.translate_notebook(root,entries,target,model,summary_job)
                            summary_job['state']='done'
                        except Exception as error:
                            summary_job.update(state='error',error=str(error))
                    threading.Thread(target=translate_batch,daemon=True).start()
                    return self.send(202,json.dumps({'id':identifier}))
                if route in ['/api/catalogue-create','/api/catalogue-open','/api/demo-install']:
                    from catalogues import create_catalogue,open_catalogue,remember_catalogue
                    quick_demo=route=='/api/demo-install' and data.get('quick') is True
                    destination=preferences_path.parent/'Getting Started' if quick_demo else data.get('destination')
                    if route!='/api/catalogue-open' and Path(str(destination or '')).resolve().is_relative_to(initial.parent.resolve()):
                        raise ValueError('Choisissez une destination en dehors du catalogue courant.')
                    if route=='/api/demo-install':
                        from demo_catalogue import install_demo
                        sample=destination/'BIOME-Demo' if quick_demo else None
                        if quick_demo and sample.exists():
                            result=open_catalogue(str(sample/'Catalogue'))
                            if not result['demo']:
                                raise ValueError('Le dossier de démonstration est déjà utilisé par un autre catalogue.')
                        else:
                            if quick_demo:
                                destination.mkdir(exist_ok=True)
                            result=install_demo(str(destination) if quick_demo else destination)
                    elif route=='/api/catalogue-create':result=create_catalogue(data.get('destination'),data.get('name'))
                    else:result=open_catalogue(data.get('location'))
                    anchor=store.workspace_anchor(result['location'])
                    remember_catalogue(settings,result['location']);initial=anchor;catalogue_required=False
                    return self.send(200,json.dumps(result,ensure_ascii=False))
                if catalogue_required and route=='/api/projects':raise ValueError('Créez ou ouvrez un catalogue avant de commencer un projet.')
                if route=='/api/diagnostics-start':
                    from diagnostics import diagnose_catalog
                    location=str(initial.parent)
                    active=next((job for job in diagnostic_jobs.values() if job['state']=='running' and job['location']==location),None)
                    if active:return self.send(200,json.dumps(active))
                    if len(diagnostic_jobs)>=8:
                        for identifier in list(diagnostic_jobs):
                            if diagnostic_jobs[identifier]['state']!='running':del diagnostic_jobs[identifier]
                    identifier=uuid.uuid4().hex
                    diagnostic_jobs[identifier]={'id':identifier,'state':'running','location':location,'checked':0,'total':None}
                    def run_diagnostic():
                        def progress(checked,total):diagnostic_jobs[identifier]={**diagnostic_jobs[identifier],'checked':checked,'total':total}
                        try:
                            result=diagnose_catalog(Path(location),check_locations=True,progress=progress)
                            diagnostic_jobs[identifier]={**diagnostic_jobs[identifier],'state':'done','result':result}
                        except Exception as error:diagnostic_jobs[identifier]={**diagnostic_jobs[identifier],'state':'error','error':str(error)}
                    threading.Thread(target=run_diagnostic,daemon=True).start()
                    return self.send(202,json.dumps(diagnostic_jobs[identifier]))
                if route=='/api/project-trash':
                    from catalogue_management import trash_project
                    return self.send(200,json.dumps(trash_project(initial.parent,root),ensure_ascii=False))
                if route=='/api/project-restore':
                    from catalogue_management import restore_project
                    return self.send(200,json.dumps(restore_project(initial.parent,data.get('id')),ensure_ascii=False))
                if route=='/api/relocate-catalogue':
                    from catalogue_management import relocate_catalogue
                    result=relocate_catalogue(initial.parent,data.get('destination'))
                    anchor=store.workspace_anchor(result['location'])
                    from catalogues import remember_catalogue
                    remember_catalogue(settings,result['location'])
                    initial=anchor
                    return self.send(201,json.dumps(result,ensure_ascii=False))
                if route=='/api/receive-preview':
                    from data_receipts import preview_receipt
                    return self.send(200,json.dumps(preview_receipt(data.get('source')),ensure_ascii=False))
                if route not in ['/api/backup','/api/restore']:
                    try: store.recover(root)
                    except store.EntryConflict:
                        if route=='/api/entries' and data.get('edit_id'):
                            entry=next((item for item in store.load(root/'records/entries.json') if item['id']==data['edit_id']),None)
                            if entry: raise store.EntryConflict(store.preserve_entry_conflict(root,entry,data))
                        raise
                if route=='/api/accounting':
                    return self.send(200,json.dumps(store.save_accounting(root,data),ensure_ascii=False))
                if route=='/api/backup':
                    from backups import create_backup
                    return self.send(201,json.dumps(create_backup(initial.parent,data.get('destination')),ensure_ascii=False))
                if route=='/api/restore':
                    from backups import restore_backup, existing_folder
                    if existing_folder(data.get('destination')).is_relative_to(initial.parent.resolve()):
                        raise ValueError('Choisissez une destination en dehors du catalogue actuel pour restaurer la copie.')
                    return self.send(201,json.dumps(restore_backup(data.get('archive'),data.get('destination')),ensure_ascii=False))
                if route=='/api/workspace':
                    anchor=store.workspace_anchor(data.get('location'))
                    from catalogues import remember_catalogue
                    remember_catalogue(settings,str(anchor.parent));initial=anchor;catalogue_required=False
                    return self.send(200,json.dumps({'location':str(initial.parent)},ensure_ascii=False))
                if route=='/api/directory-removal-preview': return self.send(200,json.dumps(store.directory_removal_preview(initial,data),ensure_ascii=False))
                if route=='/api/directory-remove': return self.send(200,json.dumps(store.remove_directory_item(initial,data),ensure_ascii=False))
                if route=='/api/directory': return self.send(201,json.dumps(store.add_directory_item(initial,data),ensure_ascii=False))
                if route=='/api/vocabularies': return self.send(200,json.dumps(store.edit_vocabulary(initial,data),ensure_ascii=False))
                if route=='/api/project-info':
                    from project_dates import checked_date_fields
                    checked_date_fields(data)
                    allow_unknown=store.load(root/'biome.json')['format_version']=='1.1'
                    return self.send(200,json.dumps(store.update_project_info(root,store.bind_directory(initial,data,allow_unknown_contact=allow_unknown)),ensure_ascii=False))
                if route=='/api/next-step': return self.send(200,json.dumps(store.update_next_step(root,data),ensure_ascii=False))
                if route=='/api/pinned-note': return self.send(200,json.dumps(store.save_pinned_note(root,data),ensure_ascii=False))
                if route=='/api/framing': return self.send(200,json.dumps(store.update_framing(root,data),ensure_ascii=False))
                if route=='/api/projects': return self.send(201,json.dumps(store.create_project(initial,data),ensure_ascii=False))
                if route=='/api/request-preview': return self.send(200,json.dumps(store.preview_request(data),ensure_ascii=False))
                if route=='/api/import-preview': return self.send(200,json.dumps(store.preview_import(data),ensure_ascii=False))
                if route=='/api/receive-data':
                    from data_receipts import receive_data
                    return self.send(201,json.dumps(receive_data(root,data),ensure_ascii=False))
                if route=='/api/dataset-access':
                    from diagnostics import check_external
                    from data_receipts import dataset_path
                    item = next((record for record in store.load(root/'records/datasets.json')
                                 if record['id'] == data.get('id')), None)
                    if not item:
                        raise ValueError('Référence introuvable')
                    location = item['location']
                    if not location.lower().startswith(('http:', 'https:')):
                        location = str(dataset_path(root, item))
                    result = check_external({'location': location})
                    return self.send(200,json.dumps({'state': result['state']}))
                if route=='/api/create-data-folder':
                    from data_folders import create_data_folder
                    return self.send(201,json.dumps(create_data_folder(root,data),ensure_ascii=False))
                if route=='/api/open-project-data-folder':
                    from data_folders import project_data_path
                    path=project_data_path(root,data.get('id'))
                    subprocess.Popen(['explorer.exe',str(path)])
                    return self.send(200,json.dumps({'opened':True}))
                if route=='/api/open-entry-file':
                    entry=next((item for item in store.load(root/'records/entries.json') if item['id']==data.get('id')),None)
                    link=next((link for link in (entry or {}).get('file_links',[]) if link['path']==data.get('path')),None)
                    if link is None: raise ValueError('Référence introuvable')
                    path=store.entry_file_path(root,link)
                    if not path.is_file(): raise ValueError('Fichier inaccessible : '+path.name)
                    subprocess.Popen(['explorer.exe','/select,'+str(path)])
                    return self.send(200,json.dumps({'opened':True}))
                if route=='/api/open-dataset':
                    from data_receipts import dataset_path
                    item=next((item for item in store.load(root/'records/datasets.json') if item['id']==data.get('id')),None)
                    if item is None: raise ValueError('Données inconnues.')
                    if item['location'].lower().startswith(('http:','https:')): raise ValueError('Ce lien web ne correspond pas à un dossier local.')
                    path=dataset_path(root,item)
                    if not path.is_absolute(): raise ValueError('Cet emplacement ne contient pas un chemin complet.')
                    if not path.exists(): raise ValueError('Emplacement inaccessible depuis cet ordinateur.')
                    subprocess.Popen(['explorer.exe',str(path if path.is_dir() else path.parent)])
                    return self.send(200,json.dumps({'opened':True}))
                if route=='/api/select-data':
                    kind=data.get('kind')
                    if kind not in ['file','folder']: raise ValueError('Sélection invalide')
                    purpose=data.get('purpose') if data.get('purpose') in ['workspace','backup','restore','receive'] else 'data'
                    picker_args=[]
                    if kind=='file' and data.get('purpose')=='entry-file':
                        from data_folders import folder_info
                        structured=folder_info(root)['structured']
                        picker_args=['-InitialDirectory',structured['data_folder_root'] if structured else str(root)]
                    result=subprocess.run(['powershell.exe','-NoProfile','-STA','-ExecutionPolicy','Bypass','-File',str(HERE/'Select-Data.ps1'),'-Kind',kind,'-Purpose',purpose,*picker_args],capture_output=True,encoding='utf-8-sig',creationflags=0x08000000)
                    if result.returncode!=0: raise ValueError('Le sélecteur Windows n’a pas pu être ouvert')
                    return self.send(200,result.stdout.strip())
                item=store.make_delivery(root,data) if route=='/api/deliveries' else store.add_dataset(root,data) if route=='/api/datasets' else store.add_entry(root,data)
                self.send(201,json.dumps(item))
            except (store.EntryConflict,store.AccountingConflict) as e: self.send(409,json.dumps(e.payload,ensure_ascii=False))
            except (ValueError,KeyError,TypeError) as e: self.send(400,json.dumps({'error':str(e)}))
            except Exception as e: self.send(500,json.dumps({'error':str(e)}))
    httpd=HTTPServer(('127.0.0.1',port),Handler)
    print(f'BIOME prototype: http://127.0.0.1:{httpd.server_port}',flush=True)
    try:
        if on_ready:on_ready(httpd.server_port)
        if window_manager:window_manager.start(httpd.shutdown)
        httpd.serve_forever()
    finally:
        httpd.server_close()
        if window_manager:window_manager.close()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--project',type=Path)
    parser.add_argument('--settings',type=Path,default=HERE/'.workspace-settings.json')
    parser.add_argument('--port',type=int,default=8765)
    args=parser.parse_args()
    root=args.project.resolve() if args.project else store.workspace_anchor(store.load(args.settings)['location']) if args.settings.exists() else (HERE.parent/'examples/ct-fire-project-v1').resolve()
    serve(root,args.port,args.settings)
