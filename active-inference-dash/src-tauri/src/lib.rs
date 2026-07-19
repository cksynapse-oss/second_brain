use serde::{Deserialize, Serialize};
use std::fs;
use std::path::PathBuf;
use tauri::Manager;

#[derive(Serialize, Deserialize, Clone)]
pub struct FloatingNote {
    pub id: String,
    pub doc_id: String,
    pub page: u32,
    pub x: f64,
    pub y: f64,
    pub text: String,
}

fn get_notes_path(app: &tauri::AppHandle) -> PathBuf {
    let mut path = app.path().home_dir().unwrap_or_else(|_| PathBuf::from("."));
    path.push(".active-inference-dash");
    path.push("data");
    path.push("floating_notes.json");
    path
}

#[tauri::command]
fn save_floating_note(app: tauri::AppHandle, note: FloatingNote) -> Result<(), String> {
    let path = get_notes_path(&app);
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).map_err(|e| e.to_string())?;
    }

    let mut notes: Vec<FloatingNote> = if path.exists() {
        let content = fs::read_to_string(&path).unwrap_or_else(|_| "[]".to_string());
        serde_json::from_str(&content).unwrap_or_else(|_| vec![])
    } else {
        vec![]
    };

    if let Some(existing) = notes.iter_mut().find(|n| n.id == note.id) {
        *existing = note;
    } else {
        notes.push(note);
    }

    let content = serde_json::to_string_pretty(&notes).map_err(|e| e.to_string())?;
    fs::write(path, content).map_err(|e| e.to_string())?;

    Ok(())
}

#[tauri::command]
fn load_floating_notes(app: tauri::AppHandle, doc_id: String) -> Result<Vec<FloatingNote>, String> {
    let path = get_notes_path(&app);
    if !path.exists() {
        return Ok(vec![]);
    }

    let content = fs::read_to_string(&path).map_err(|e| e.to_string())?;
    let notes: Vec<FloatingNote> = serde_json::from_str(&content).unwrap_or_else(|_| vec![]);
    
    let filtered = notes.into_iter().filter(|n| n.doc_id == doc_id).collect();
    Ok(filtered)
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
  tauri::Builder::default()
    .invoke_handler(tauri::generate_handler![save_floating_note, load_floating_notes])
    .setup(|app| {
      if cfg!(debug_assertions) {
        app.handle().plugin(
          tauri_plugin_log::Builder::default()
            .level(log::LevelFilter::Info)
            .build(),
        )?;
      }
      Ok(())
    })
    .run(tauri::generate_context!())
    .expect("error while running tauri application");
}
