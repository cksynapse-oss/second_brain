import { invoke } from '@tauri-apps/api/core';

let currentDocId = null;
let currentPageNum = 1;

export async function openReader(docId, pdfUrl, title) {
  const modal = document.getElementById('reader-modal');
  const titleEl = document.getElementById('reader-title');
  const closeBtn = document.getElementById('reader-close');
  const canvas = document.getElementById('pdf-canvas');
  const notesLayer = document.getElementById('floating-notes-layer');
  
  if (!modal || !canvas) return;

  currentDocId = docId;
  titleEl.textContent = title || "Universal Reader";
  notesLayer.innerHTML = ''; // Clear old notes
  modal.classList.remove('hidden');

  closeBtn.onclick = () => {
    modal.classList.add('hidden');
    currentDocId = null;
  };

  // Setup pdf.js
  const pdfjsLib = window.pdfjsLib || window['pdfjs-dist/build/pdf'];
  if (!pdfjsLib) {
    console.error("PDF.js not loaded");
    alert("Error: PDF.js library failed to load.");
    return;
  }
  
  // Set worker
  pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.4.120/pdf.worker.min.js';

  try {
    const loadingTask = pdfjsLib.getDocument(pdfUrl);
    const pdf = await loadingTask.promise;
    
    // Fetch first page for now
    const page = await pdf.getPage(1);
    currentPageNum = 1;
    
    const scale = 1.5;
    const viewport = page.getViewport({ scale: scale });

    const context = canvas.getContext('2d');
    canvas.height = viewport.height;
    canvas.width = viewport.width;
    
    notesLayer.style.width = `${viewport.width}px`;
    notesLayer.style.height = `${viewport.height}px`;

    const renderContext = {
      canvasContext: context,
      viewport: viewport
    };
    await page.render(renderContext).promise;

    // Load existing notes from Rust Backend
    await loadNotesFromBackend();

    // Setup Click listener for new notes
    setupNoteCreation(canvas, notesLayer);

  } catch (error) {
    console.error('Error loading PDF:', error);
  }
}

async function loadNotesFromBackend() {
  if (!currentDocId) return;
  try {
    const notes = await invoke('load_floating_notes', { docId: currentDocId });
    const notesLayer = document.getElementById('floating-notes-layer');
    
    notes.forEach(note => {
      if (note.page === currentPageNum) {
        renderNotePin(note.x, note.y, note.text, notesLayer);
      }
    });
  } catch (error) {
    console.error("Failed to load notes via Tauri IPC:", error);
  }
}

function setupNoteCreation(canvas, notesLayer) {
  canvas.onclick = (e) => {
    if (!e.shiftKey) return; // Only trigger on Shift+Click
    
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    // Prevent multiple editors
    const existingEditor = document.querySelector('.floating-note-editor');
    if (existingEditor) existingEditor.remove();

    createNoteEditor(x, y, notesLayer);
  };
}

function createNoteEditor(x, y, notesLayer) {
  const editor = document.createElement('div');
  editor.className = 'floating-note-editor';
  // Position editor near click but keep it within view
  editor.style.left = `${x}px`;
  editor.style.top = `${y}px`;
  editor.style.pointerEvents = 'auto'; // allow clicking inside editor

  editor.innerHTML = `
    <textarea placeholder="Write a note here... (Markdown supported)"></textarea>
    <div class="actions">
      <button class="cancel">Cancel</button>
      <button class="save">Save Note</button>
    </div>
  `;

  notesLayer.appendChild(editor);
  
  const textarea = editor.querySelector('textarea');
  textarea.focus();

  editor.querySelector('.cancel').onclick = () => editor.remove();
  
  editor.querySelector('.save').onclick = async () => {
    const text = textarea.value.trim();
    if (text) {
      const note = {
        id: 'note_' + Date.now(),
        doc_id: currentDocId,
        page: currentPageNum,
        x: x,
        y: y,
        text: text
      };
      
      try {
        await invoke('save_floating_note', { note });
        renderNotePin(x, y, text, notesLayer);
      } catch (err) {
        console.error("Failed to save note:", err);
      }
    }
    editor.remove();
  };
}

function renderNotePin(x, y, text, notesLayer) {
  const pin = document.createElement('div');
  pin.className = 'floating-note-pin';
  pin.style.left = `${x}px`;
  pin.style.top = `${y}px`;
  pin.style.pointerEvents = 'auto';
  pin.title = text; // simple tooltip for now
  
  pin.onclick = () => {
    // Prevent multiple editors
    const existingEditor = document.querySelector('.floating-note-editor');
    if (existingEditor) existingEditor.remove();
    createNoteEditor(x, y, notesLayer);
    const editor = document.querySelector('.floating-note-editor');
    if (editor) {
      editor.querySelector('textarea').value = text;
    }
  };

  notesLayer.appendChild(pin);
}
