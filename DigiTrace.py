from flask import Flask, render_template, request, jsonify
import os
import ctypes
import string
from werkzeug.utils import secure_filename
import mimetypes
from datetime import datetime
try:
    from PyPDF2 import PdfReader
except Exception:
    PdfReader = None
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
    <title>{% block title %}Interface Web{% endblock %} - DigiTrace</title>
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
                    <span>Analyse</span>
                </a>
                <a class="button is-light is-medium" href="#disques">
                    <span class="icon"><i class="fas fa-hdd"></i></span>
                    <span>Disques</span>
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
    </div>
    <script>
    document.addEventListener('DOMContentLoaded', function(){
        const dropzone = document.getElementById('dropzone');
        const fileInput = document.getElementById('fileInput');
        const browseBtn = document.getElementById('browseBtn');
        const uploadStatus = document.getElementById('uploadStatus');
        const modalBody = document.getElementById('metaModalBody');
        const modalBg = document.getElementById('metaModalBg');
        const modalClose = document.getElementById('metaModalClose');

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
        function openModal(){ var m=document.getElementById('metaModal'); if(m){ m.classList.add('is-active'); } }
        function closeModal(){ var m=document.getElementById('metaModal'); if(m){ m.classList.remove('is-active'); } }
        if(modalBg) modalBg.addEventListener('click', closeModal);
        if(modalClose) modalClose.addEventListener('click', closeModal);

        function renderMeta(files){
            if(!files || !files.length){ return '<p>Aucune métadonnée</p>'; }
            const head = '<thead><tr><th>Fichier</th><th>Taille (KB)</th><th>Type</th><th>Créé</th><th>Modifié</th><th>Détails</th></tr></thead>';
            const rows = files.map(f => {
                const m = f.metadata || {};
                const details = Object.keys(m).map(k => `<div><strong>${k}</strong>: ${m[k]}</div>`).join('') || '-';
                return `<tr>
                    <td>${f.name}</td>
                    <td>${f.size_kb}</td>
                    <td>${f.mime}</td>
                    <td>${f.created}</td>
                    <td>${f.modified}</td>
                    <td>${details}</td>
                </tr>`;
            }).join('');
            return `<table class="table is-fullwidth is-striped">${head}<tbody>${rows}</tbody></table>`;
        }

        function handleFiles(files){
            if(!files || files.length === 0){ return; }
            const formData = new FormData();
            Array.from(files).forEach(f => formData.append('files', f));
            uploadStatus.innerHTML = '<p>Transfert en cours...</p>';
            fetch('{{ url_for('upload') }}', { method: 'POST', body: formData })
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
                  if(modalBody){ modalBody.innerHTML = renderMeta(data.files || []); }
                  openModal();
              })
              .catch(err => {
                  uploadStatus.innerHTML = '<p class="has-text-danger">' + (err && err.message ? err.message : 'Erreur réseau') + '</p>';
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
                fetch('{{ url_for('api_disks') }}')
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
<!-- Modal métadonnées -->
<div id="metaModal" class="modal">
  <div id="metaModalBg" class="modal-background"></div>
  <div class="modal-card">
    <header class="modal-card-head">
      <p class="modal-card-title">Métadonnées des fichiers</p>
      <button id="metaModalClose" class="delete" aria-label="close"></button>
    </header>
    <section id="metaModalBody" class="modal-card-body">
      <!-- Table rendue dynamiquement -->
    </section>
    <footer class="modal-card-foot">
      <button id="metaModalClose2" class="button">Fermer</button>
    </footer>
  </div>
  <button class="modal-close is-large" aria-label="close"></button>
  <script>
    (function(){
      var closeBtn2 = document.getElementById('metaModalClose2');
      if(closeBtn2){ closeBtn2.addEventListener('click', function(){
        var modal = document.getElementById('metaModal');
        if(modal) modal.classList.remove('is-active');
      });}
    })();
  </script>
</div>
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
    bitmask = ctypes.windll.kernel32.GetLogicalDrives()
    drives = []
    for index, letter in enumerate(string.ascii_uppercase):
        if bitmask & (1 << index):
            drives.append(f"{letter}:\\")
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

            results.append({ **base_meta, 'metadata': specific })

        if not results:
            return jsonify({ 'success': False, 'error': 'Aucun fichier valide' }), 400
        return jsonify({ 'success': True, 'files': results })
    except Exception as exc:
        return jsonify({ 'success': False, 'error': str(exc) }), 500

if __name__ == '__main__':
    # Créer les templates automatiquement
    create_templates()
    app.run(debug=True, host='0.0.0.0', port=5000)