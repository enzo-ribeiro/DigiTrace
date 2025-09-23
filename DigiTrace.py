from flask import Flask, render_template, request, jsonify
import os
import ctypes
import shutil
import string
from werkzeug.utils import secure_filename
import mimetypes
from datetime import datetime
from flask import request
try:
    from PyPDF2 import PdfReader
    from PyPDF2 import PdfWriter
except Exception:
    PdfReader = None
    PdfWriter = None
try:
    import docx
except Exception:
    docx = None
try:
    from PIL import Image
except Exception:
    Image = None

app = Flask(__name__)
app.secret_key = 'votre-cle-secrete-ici'

# Configuration des templates
if not os.path.exists('templates'):
    os.makedirs('templates')
if not os.path.exists('uploads'):
    os.makedirs('uploads')

# Persistance simple des mises à jour de métadonnées
METADATA_STORE_PATH = os.path.join('uploads', 'metadata.json')

def load_metadata_store():
    try:
        if os.path.exists(METADATA_STORE_PATH):
            import json
            with open(METADATA_STORE_PATH, 'r', encoding='utf-8') as f:
                return json.load(f) or {}
    except Exception:
        pass
    return {}

def save_metadata_store(store):
    try:
        import json
        with open(METADATA_STORE_PATH, 'w', encoding='utf-8') as f:
            json.dump(store, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False

@app.route('/')
def index():
    return render_template('index.html')


def create_templates():
    """Crée automatiquement les fichiers templates"""
    
    # Template de base
    base_template = '''<!DOCTYPE html>
<html lang="fr" data-theme="light">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>DigiTrace</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bulma@0.9.4/css/bulma.min.css">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <style>
        html { scroll-behavior: smooth; }
        html, body {
            height: 100%;
        }
        .section, .hero {
            min-height: 100vh;
            display: flex;
            align-items: center;
        }
        .hero .hero-body {
            width: 100%;
        }
        /* Dark theme "bohème chic" palette */
        :root {
            --bg: #f6f8f5;
            --text: #2b2f2b;
            --muted: #6b716b;
            --surface-1: #ffffff;
            --surface-2: #eef3ee;
            --border: #d6ded6;
            --primary: #7fa37a;
            --accent: #b7c8a6;
            --accent-2: #dfe8d6;
            --link: #2e7d32;
            --highlight: #c9d7be;
        }
        html[data-theme="light"] body {
            background-color: var(--bg);
            color: var(--text);
        }
        html[data-theme="light"] a { color: var(--link); }
        html[data-theme="light"] .hero-gradient {
            background: linear-gradient(135deg, var(--primary) 0%, var(--accent) 50%, var(--accent-2) 100%);
        }
        /* Homepage full background gradient */
        body.home-bg {
            background: linear-gradient(135deg, var(--primary) 0%, var(--accent) 50%, var(--accent-2) 100%) fixed !important;
            background-size: cover !important;
            background-position: center center !important;
        }
        body.home-bg .section,
        body.home-bg .hero { background: transparent !important; }
        body.home-bg .has-background-light { background-color: transparent !important; }
        /* Ensure hero shows gradient even if other styles interfere */
        .hero.hero-gradient { position: relative; overflow: hidden; }
        .hero.hero-gradient::before {
            content: '';
            position: absolute;
            top: 0; left: 0; right: 0; bottom: 0;
            background: linear-gradient(135deg, var(--primary) 0%, var(--accent) 50%, var(--accent-2) 100%);
            z-index: 0;
        }
        .hero.hero-gradient .hero-body { position: relative; z-index: 1; }
        html[data-theme="light"] .box,
        html[data-theme="light"] .card,
        html[data-theme="light"] .notification,
        html[data-theme="light"] .table,
        html[data-theme="light"] .modal-card,
        html[data-theme="light"] .dropdown-content {
            background-color: var(--surface-1);
            color: var(--text);
            border-color: var(--border);
        }
        html[data-theme="light"] .card-header,
        html[data-theme="light"] .card-footer {
            background-color: var(--surface-1);
            border-color: var(--border);
        }
        html[data-theme="light"] .has-background-light { background-color: var(--surface-2) !important; }
        html[data-theme="light"] .content h1,
        html[data-theme="light"] .content h2,
        html[data-theme="light"] .content h3,
        html[data-theme="light"] .content h4,
        html[data-theme="light"] .content h5 { color: var(--text); }
        html[data-theme="light"] .title { color: var(--text); }
        html[data-theme="light"] .content p, 
        html[data-theme="light"] .content li { color: var(--text); }
        html[data-theme="light"] hr { background-color: var(--border); }
        html[data-theme="light"] .card-header-title { color: var(--text); }
        html[data-theme="light"] .subtitle { color: var(--muted); }
        /* Inputs */
        html[data-theme="light"] .input,
        html[data-theme="light"] .textarea,
        html[data-theme="light"] .select select {
            background-color: var(--surface-2);
            color: var(--text);
            border-color: var(--border);
        }
        html[data-theme="light"] input[type="radio"],
        html[data-theme="light"] input[type="checkbox"] {
            accent-color: var(--accent);
        }
        html[data-theme="light"] .input::placeholder,
        html[data-theme="light"] .textarea::placeholder { color: var(--muted); }
        /* Buttons */
        html[data-theme="light"] .button {
            background-color: var(--surface-2);
            color: var(--text);
            border-color: var(--border);
        }
        html[data-theme="light"] .button:hover { filter: brightness(1.1); }
        html[data-theme="light"] .button.is-primary {
            background-color: var(--primary);
            border-color: var(--primary);
            color: white;
        }
        html[data-theme="light"] .button.is-light {
            background-color: rgba(231,215,201,0.12);
            color: var(--link);
            border-color: rgba(231,215,201,0.22);
        }
        html[data-theme="light"] .button.is-primary.is-outlined {
            background-color: transparent;
            color: var(--primary);
            border-color: var(--primary);
        }
        html[data-theme="light"] .button.is-primary.is-outlined:hover {
            background-color: rgba(110, 75, 125, 0.16);
        }
        /* Tags badges */
        html[data-theme="light"] .tag.is-primary { background-color: var(--primary); color: #fff; }
        html[data-theme="light"] .tag.is-info { background-color: var(--accent-2); color: #0f0d0c; }
        html[data-theme="light"] .tag.is-warning { background-color: var(--highlight); color: #0f0d0c; }
        html[data-theme="light"] .tag.is-danger { background-color: #9b2226; color: #fff; }
        /* Selection */
        ::selection { background: rgba(194,163,107,0.35); color: #fff; }
        /* Tables */
        html[data-theme="light"] table.table thead th { color: var(--muted); border-color: var(--border); }
        html[data-theme="light"] table.table td { border-color: var(--border); }
        /* Home FAB */
        html[data-theme="light"] .home-fab {
            background: var(--surface-1);
            color: var(--text);
            border: 1px solid var(--border);
        }
        .home-fab {
            position: fixed;
            top: 16px;
            left: 16px;
            z-index: 1000;
            width: 44px;
            height: 44px;
            border-radius: 9999px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background: #ffffff;
            color: #363636;
            border: 1px solid #dbdbdb;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            transition: transform 0.15s ease, box-shadow 0.2s ease;
            text-decoration: none;
        }
        .home-fab:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 18px rgba(0,0,0,0.12);
        }
        .hero.hero-gradient {
            background: linear-gradient(135deg, var(--primary) 0%, var(--accent) 50%, var(--accent-2) 100%) !important;
            background-size: cover !important;
            background-position: center center !important;
        }
        .card-hover {
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        .card-hover:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 25px rgba(0,0,0,0.15);
        }
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 10px;
        }
    </style>
</head>
 <body {% block body_attrs %}{% endblock %}>  
     <a class="home-fab" href="{{ url_for('index') }}" title="Accueil">
         <span class="icon is-small"><i class="fas fa-home"></i></span>
     </a>
    <!-- Contenu principal -->
    {% block content %}{% endblock %}
</body>
</html>'''

    # Page d'accueil
    index_template = '''{% extends "base.html" %}

{% block title %}Accueil{% endblock %}

{% block body_attrs %}class="home-bg"{% endblock %}

{% block content %}
<!-- Hero Section -->
<section id="hero" class="hero is-large hero-gradient">
    <div class="hero-body">
        <div class="container has-text-centered">
            <h1 class="title is-1 has-text-white">
                <i class="fas fa-terminal"></i>&nbsp;DigiTrace
            </h1>
            <h2 class="subtitle is-3 has-text-white">
                La ToolBox qu'il vous faut
            </h2>
            <div class="buttons is-centered" style="margin-top: 2rem;">
                <a class="button is-light is-medium" href="#analyse">
                    <span class="icon"><i class="fas fa-file-upload"></i></span>
                    <span>Analyse de fichiers</span>
                </a>
                <a class="button is-light is-medium" href="#disques">
                    <span class="icon"><i class="fas fa-hdd"></i></span>
                    <span>Disques Locaux</span>
                </a>
            </div>
        </div>
    </div>
</section>

<!-- Analyse: Zone de glisser-déposer -->
<section id="analyse" class="section has-background-light">
    <div class="container">
        <h2 class="title is-3">Analyse de fichiers</h2>
        <div id="dropzone" class="box has-text-centered" style="padding: 3rem; border: 2px dashed var(--border); background-color: var(--surface-1);">
            <p class="title is-5">Glissez-déposez vos fichiers ici</p>
            <p class="subtitle is-6">ou cliquez pour sélectionner</p>
            <input id="fileInput" type="file" multiple style="display:none" />
            <button id="browseBtn" class="button is-primary is-medium">Choisir des fichiers</button>
            <div id="uploadStatus" class="content" style="margin-top: 1rem;"></div>
        </div>
        <div id="metaConsoleBox" class="box" style="background-color: var(--surface-1); display:none;">
            <p class="title is-6" style="margin-bottom: 0.75rem;">
                <span class="icon"><i class="fas fa-terminal"></i></span>
                <span>Console des métadonnées</span>
            </p>
            <pre id="metaConsole" style="max-height: 320px; overflow: auto; margin: 0; white-space: pre-wrap; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace; background: var(--surface-2); padding: 1rem; border: 1px solid var(--border);"></pre>
        </div>
        <div id="metaForms" class="box" style="background-color: var(--surface-1); display:none;"></div>
    </div>
    <script>
    document.addEventListener('DOMContentLoaded', function(){
        const dropzone = document.getElementById('dropzone');
        const fileInput = document.getElementById('fileInput');
        const browseBtn = document.getElementById('browseBtn');
        const uploadStatus = document.getElementById('uploadStatus');
        const metaConsole = document.getElementById('metaConsole');

        function preventDefaults(e){ e.preventDefault(); e.stopPropagation(); }
        ['dragenter','dragover','dragleave','drop'].forEach(eventName => {
            dropzone.addEventListener(eventName, preventDefaults, false);
        });
        dropzone.addEventListener('dragover', () => dropzone.classList.add('is-primary'));
        dropzone.addEventListener('dragleave', () => dropzone.classList.remove('is-primary'));
        dropzone.addEventListener('drop', handleDrop);
        browseBtn.addEventListener('click', () => fileInput.click());
        fileInput.addEventListener('change', () => handleFiles(fileInput.files));

        function handleDrop(e){
            dropzone.classList.remove('is-primary');
            const dt = e.dataTransfer;
            const files = dt.files;
            handleFiles(files);
        }
        function formatMetaConsole(files){
            if(!files || !files.length){ return 'Aucune métadonnée.'; }
            const detailOrder = [
                'dpi','height','mode','type','width','pages','title','author','producer',
                'category','comments','created','last_modified_by','modified','note','warning','error'
            ];
            const lines = [];
            files.forEach((f, idx) => {
                lines.push(`${f.name}`);
                lines.push(`  Taille: ${f.size_kb} KB`);
                lines.push(`  Type: ${f.mime}`);
                lines.push(`  Créé: ${f.created}`);
                lines.push(`  Modifié: ${f.modified}`);
                const m = f.metadata || {};
                const keys = Object.keys(m || {});
                if(keys.length){
                    lines.push('  Détails:');
                    const ordered = detailOrder.filter(k => keys.includes(k));
                    const remaining = keys.filter(k => !detailOrder.includes(k)).sort();
                    [...ordered, ...remaining].forEach(k => {
                        const v = m[k];
                        lines.push(`    - ${k}: ${Array.isArray(v) ? v.join(',') : v}`);
                    });
                }
                lines.push('');
            });
            return lines.join('\\n');
        }

        function isEditableKey(key){
            const nonEditable = ['pages','width','height','mode','dpi','type'];
            return !nonEditable.includes(key);
        }

        function renderForms(files){
            const container = document.getElementById('metaForms');
            if(!container){ return; }
            if(!files || !files.length){ container.innerHTML = ''; return; }
            const html = files.map((f, idx) => {
                const m = f.metadata || {};
                const keys = Object.keys(m || {});
                const editable = keys.filter(isEditableKey);
                const fields = editable.map(k => {
                    const val = m[k] == null ? '' : m[k];
                    return `<div class="field">
                        <label class="label">${k}</label>
                        <div class="control"><input class="input" name="${k}" value="${String(val)}" /></div>
                    </div>`;
                }).join('') || '<p class="is-size-7 has-text-grey">Aucun champ modifiable détecté.</p>';
                return `<div class="card" style="margin-bottom: 1rem;">
                    <header class="card-header">
                        <p class="card-header-title">${f.name}</p>
                    </header>
                    <div class="card-content">
                        <form data-file-index="${idx}">
                            ${fields}
                            <div class="field is-grouped">
                                <div class="control">
                                    <button type="submit" class="button is-primary">Valider</button>
                                </div>
                            </div>
                        </form>
                    </div>
                </div>`;
            }).join('');
            container.innerHTML = html;
            // Afficher le conteneur des formulaires lorsqu'il y a des fichiers
            container.style.display = (files && files.length) ? 'block' : 'none';

            Array.from(container.querySelectorAll('form')).forEach(form => {
                form.addEventListener('submit', function(e){
                    e.preventDefault();
                    const index = Number(this.getAttribute('data-file-index'));
                    const file = files[index];
                    const data = {};
                    Array.from(this.elements).forEach(el => {
                        if(el.name){ data[el.name] = el.value; }
                    });
                    fetch("{{ url_for('update_metadata') }}", {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ name: file.name, updates: data })
                    })
                    .then(r => r.json())
                    .then(resp => {
                        uploadStatus.innerHTML = '<p class="has-text-success">Méta‑données envoyées.</p>';
                        if(!window.__lastFiles || !Array.isArray(window.__lastFiles)){
                            window.__lastFiles = files;
                        }
                        const target = window.__lastFiles[index];
                        target.metadata = Object.assign({}, target.metadata || {}, data);
                        if(metaConsole){ metaConsole.textContent = formatMetaConsole(window.__lastFiles); }
                        renderForms(window.__lastFiles);
                    })
                    .catch(() => {
                        uploadStatus.innerHTML = '<p class=\"has-text-danger\">Échec d\'envoi.</p>';
                    });
                });
            });
        }

        function handleFiles(files){
            if(!files || files.length === 0){ return; }
            const formData = new FormData();
            Array.from(files).forEach(f => formData.append('files', f));
            uploadStatus.innerHTML = '<p>Transfert en cours...</p>';
            const consoleBox = document.getElementById('metaConsoleBox');
            if(consoleBox){ consoleBox.style.display = 'none'; }
            if(metaConsole){ metaConsole.textContent = ''; }
            const formsBox = document.getElementById('metaForms');
            if(formsBox){ formsBox.style.display = 'none'; formsBox.innerHTML = ''; }
            fetch("{{ url_for('upload') }}", { method: 'POST', body: formData })
              .then(async (r) => {
                  let data;
                  try {
                      data = await r.json();
                  } catch (e) {
                      const text = await r.text();
                      throw new Error('HTTP ' + r.status + ' ' + r.statusText + (text ? (' - ' + text) : ''));
                  }
                  if(!r.ok || !data.success){
                      const message = (data && (data.error || data.message)) || ('HTTP ' + r.status);
                      throw new Error(message);
                  }
                  return data;
              })
              .then(data => {
                  uploadStatus.innerHTML = '';
                  const files = data.files || [];
                  const consoleBox = document.getElementById('metaConsoleBox');
                  if(metaConsole){ metaConsole.textContent = formatMetaConsole(files); }
                  if(consoleBox){ consoleBox.style.display = files.length ? 'block' : 'none'; }
                  renderForms(files);
              })
              .catch(err => {
                  uploadStatus.innerHTML = '<p class="has-text-danger">' + (err && err.message ? err.message : 'Erreur réseau') + '</p>';
                  const consoleBox = document.getElementById('metaConsoleBox');
                  if(consoleBox){ consoleBox.style.display = 'none'; }
                  const formsBox = document.getElementById('metaForms');
                  if(formsBox){ formsBox.style.display = 'none'; formsBox.innerHTML = ''; }
              });
        }
    });
    </script>
</section>

<!-- Volet déroulant des disques locaux -->
<section id="disques" class="section has-background-light">
    <div class="container">
        <h2 class="title is-3">Disques locaux</h2>
        <div class="card">
            <header class="card-header">
                <p class="card-header-title">Sélection du disque</p>
                <a id="toggleDisks" class="card-header-icon" aria-label="more options">
                    <span class="icon">
                        <i class="fas fa-angle-down" aria-hidden="true"></i>
                    </span>
                </a>
            </header>
            <div id="diskPanel" class="card-content" style="display:none">
                <div id="diskList" class="content">Chargement...</div>
            </div>
        </div>
    </div>
    <script>
    (function(){
        const toggle = document.getElementById('toggleDisks');
        const panel = document.getElementById('diskPanel');
        const list = document.getElementById('diskList');
        let loaded = false;
        toggle.addEventListener('click', () => {
            const isHidden = panel.style.display === 'none';
            panel.style.display = isHidden ? 'block' : 'none';
            if(isHidden && !loaded){
                fetch("{{ url_for('api_disks') }}")
                  .then(r => r.json())
                  .then(data => {
                      loaded = true;
                      if(data.drives && data.drives.length){
                          list.innerHTML = '<ul>' + data.drives.map(d => `<li><label class="radio"><input type="radio" name="drive" value="${d}"> ${d}</label></li>`).join('') + '</ul>';
                      } else {
                          list.innerHTML = '<p>Aucun disque détecté.</p>';
                      }
                  })
                  .catch(() => list.innerHTML = '<p class="has-text-danger">Impossible de charger les disques.</p>');
            }
        });
    })();
    </script>
</section>
<!-- Zone console pour les métadonnées; le contenu est géré ci-dessus -->
{% endblock %}'''

    # Écrire les fichiers templates
    templates = {
        'base.html': base_template,
        'index.html': index_template,
    }
    
    for filename, content in templates.items():
        with open(f'templates/{filename}', 'w', encoding='utf-8') as f:
            f.write(content)

# Liste des disques Windows
def list_windows_drives():
    """Retourne uniquement les disques locaux (DRIVE_FIXED) avec capacité et espace libre."""
    kernel32 = ctypes.windll.kernel32
    get_logical_drives = kernel32.GetLogicalDrives
    get_drive_type = kernel32.GetDriveTypeW

    DRIVE_UNKNOWN = 0
    DRIVE_NO_ROOT_DIR = 1
    DRIVE_REMOVABLE = 2
    DRIVE_FIXED = 3
    DRIVE_REMOTE = 4
    DRIVE_CDROM = 5
    DRIVE_RAMDISK = 6

    bitmask = get_logical_drives()
    drives = []
    for index, letter in enumerate(string.ascii_uppercase):
        if not (bitmask & (1 << index)):
            continue
        root_path = f"{letter}:\\"
        dtype = int(get_drive_type(ctypes.c_wchar_p(root_path)))
        if dtype != DRIVE_FIXED:
            continue
        try:
            usage = shutil.disk_usage(root_path)
            total_gb = round(usage.total / (1024**3), 2)
            free_gb = round(usage.free / (1024**3), 2)
        except Exception:
            total_gb = None
            free_gb = None
        drives.append({
            'path': root_path,
            'type': 'fixed',
            'total_gb': total_gb,
            'free_gb': free_gb
        })
    return drives

@app.route('/api/disks')
def api_disks():
    try:
        drives = list_windows_drives()
        return jsonify({ 'drives': drives })
    except Exception as exc:
        return jsonify({ 'drives': [], 'error': str(exc) }), 500


@app.route('/upload', methods=['POST'])
def upload():
    try:
        if 'files' not in request.files:
            return jsonify({ 'success': False, 'error': 'Aucun fichier reçu' }), 400
        files = request.files.getlist('files')
        results = []
        for file in files:
            if not file.filename:
                continue
            filename = secure_filename(file.filename)
            dest_path = os.path.join('uploads', filename)
            file.save(dest_path)

            ext = os.path.splitext(filename)[1].lower()
            mime, _ = mimetypes.guess_type(filename)
            size_bytes = os.path.getsize(dest_path)
            created_ts = os.path.getctime(dest_path)
            modified_ts = os.path.getmtime(dest_path)
            base_meta = {
                'name': filename,
                'path': dest_path,
                'size_bytes': size_bytes,
                'size_kb': round(size_bytes / 1024, 2),
                'mime': mime or 'application/octet-stream',
                'created': datetime.fromtimestamp(created_ts).isoformat(timespec='seconds'),
                'modified': datetime.fromtimestamp(modified_ts).isoformat(timespec='seconds')
            }

            specific = {}
            if ext == '.pdf':
                if PdfReader is not None:
                    try:
                        reader = PdfReader(dest_path)
                        info = reader.metadata or {}
                        specific = {
                            'type': 'pdf',
                            'pages': len(reader.pages),
                            'title': getattr(info, 'title', None) or info.get('/Title') if isinstance(info, dict) else None,
                            'author': getattr(info, 'author', None) or info.get('/Author') if isinstance(info, dict) else None,
                            'producer': getattr(info, 'producer', None) or info.get('/Producer') if isinstance(info, dict) else None,
                        }
                    except Exception as exc:
                        specific = { 'type': 'pdf', 'error': str(exc) }
                else:
                    specific = { 'type': 'pdf', 'warning': 'PyPDF2 non installé' }
            elif ext == '.docx':
                if docx is not None:
                    try:
                        d = docx.Document(dest_path)
                        cp = d.core_properties
                        specific = {
                            'type': 'docx',
                            'title': cp.title,
                            'author': cp.author,
                            'category': cp.category,
                            'comments': cp.comments,
                            'created': cp.created.isoformat() if cp.created else None,
                            'last_modified_by': cp.last_modified_by,
                            'modified': cp.modified.isoformat() if cp.modified else None,
                        }
                    except Exception as exc:
                        specific = { 'type': 'docx', 'error': str(exc) }
                else:
                    specific = { 'type': 'docx', 'warning': 'python-docx non installé' }
            elif ext == '.png':
                if Image is not None:
                    try:
                        with Image.open(dest_path) as im:
                            specific = {
                                'type': 'png',
                                'width': im.width,
                                'height': im.height,
                                'mode': im.mode,
                            }
                            if im.info:
                                # include some textual info keys if present
                                text_keys = ['dpi', 'transparency', 'gamma']
                                for k in text_keys:
                                    if k in im.info:
                                        specific[k] = im.info[k]
                    except Exception as exc:
                        specific = { 'type': 'png', 'error': str(exc) }
                else:
                    specific = { 'type': 'png', 'warning': 'Pillow non installé' }
            else:
                specific = { 'type': ext.lstrip('.'), 'note': 'type non spécifique' }

            # Fusionner avec mises à jour persistées
            persisted = load_metadata_store()
            updates_for_file = persisted.get(filename, {})
            merged_specific = { **specific }
            for k, v in updates_for_file.items():
                merged_specific[k] = v
            results.append({ **base_meta, 'metadata': merged_specific })

        if not results:
            return jsonify({ 'success': False, 'error': 'Aucun fichier valide' }), 400
        return jsonify({ 'success': True, 'files': results })
    except Exception as exc:
        return jsonify({ 'success': False, 'error': str(exc) }), 500

@app.route('/update_metadata', methods=['POST'])
def update_metadata():
    try:
        data = request.get_json(force=True, silent=True) or {}
        name = data.get('name')
        updates = data.get('updates') or {}
        if not name:
            return jsonify({ 'success': False, 'error': 'Nom de fichier manquant' }), 400
        # Persister dans le store JSON côté serveur
        store = load_metadata_store()
        current = store.get(name, {})
        current.update({ k: v for k, v in updates.items() })
        store[name] = current
        ok = save_metadata_store(store)
        if not ok:
            return jsonify({ 'success': False, 'error': "Échec d'enregistrement" }), 500
        # Tenter d'écrire dans le fichier source (PDF, DOCX)
        applied = False
        apply_error = None
        try:
            src_path = os.path.join('uploads', name)
            ext = os.path.splitext(name)[1].lower()
            if ext == '.pdf' and PdfReader is not None and PdfWriter is not None and os.path.exists(src_path):
                reader = PdfReader(src_path)
                writer = PdfWriter()
                for page in reader.pages:
                    writer.add_page(page)
                meta = reader.metadata or {}
                # Construire dict de métadonnées PDF (clés /Title, /Author, /Producer)
                pdf_meta = {}
                title = updates.get('title', current.get('title'))
                author = updates.get('author', current.get('author'))
                producer = updates.get('producer', current.get('producer'))
                if title is not None:
                    pdf_meta['/Title'] = str(title)
                if author is not None:
                    pdf_meta['/Author'] = str(author)
                if producer is not None:
                    pdf_meta['/Producer'] = str(producer)
                # Conserver autres paires existantes simples
                for k, v in meta.items() if isinstance(meta, dict) else []:
                    if k not in pdf_meta and isinstance(v, (str, int, float)):
                        pdf_meta[k] = v
                if pdf_meta:
                    writer.add_metadata(pdf_meta)
                tmp_path = src_path + '.tmp'
                with open(tmp_path, 'wb') as out_f:
                    writer.write(out_f)
                os.replace(tmp_path, src_path)
                applied = True
            elif ext == '.docx' and docx is not None and os.path.exists(src_path):
                d = docx.Document(src_path)
                cp = d.core_properties
                if 'title' in updates or 'title' in current:
                    cp.title = str(updates.get('title', current.get('title') or ''))
                if 'author' in updates or 'author' in current:
                    cp.author = str(updates.get('author', current.get('author') or ''))
                if 'category' in updates or 'category' in current:
                    cp.category = str(updates.get('category', current.get('category') or ''))
                if 'comments' in updates or 'comments' in current:
                    cp.comments = str(updates.get('comments', current.get('comments') or ''))
                if 'last_modified_by' in updates or 'last_modified_by' in current:
                    cp.last_modified_by = str(updates.get('last_modified_by', current.get('last_modified_by') or ''))
                # created/modified dates: on ignore ici (formats ISO compliqués)
                d.save(src_path)
                applied = True
        except Exception as _exc:
            apply_error = str(_exc)
        return jsonify({ 'success': True, 'name': name, 'updates': store[name], 'applied_to_file': applied, 'apply_error': apply_error })
    except Exception as exc:
        return jsonify({ 'success': False, 'error': str(exc) }), 500

if __name__ == '__main__':
    # Créer les templates automatiquement
    create_templates()
    app.run(debug=True, host='0.0.0.0', port=5000)