// Learn more about Tauri commands at https://tauri.app/develop/calling-rust/
#[tauri::command]
fn fetch_field_pulse() -> String {
    let dummy_data = r#"[
        {
            "id": "arxiv_1",
            "title": "Variational Free Energy and the Laplace Assumption",
            "source": "arXiv:q-bio.NC",
            "date": "2026-06-18",
            "category": "Policy Refinement",
            "surprise_score": 0.85
        },
        {
            "id": "github_1",
            "title": "pymdp/pull/42: Add continuous state space support",
            "source": "GitHub: infer-actively/pymdp",
            "date": "2026-06-19",
            "category": "Epistemic Expansion",
            "surprise_score": 0.60
        },
        {
            "id": "reddit_1",
            "title": "Is anyone using Active Inference for LLM planning?",
            "source": "r/MachineLearning",
            "date": "2026-06-19",
            "category": "Anomaly",
            "surprise_score": 0.95
        }
    ]"#;
    dummy_data.to_string()
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .invoke_handler(tauri::generate_handler![fetch_field_pulse])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
