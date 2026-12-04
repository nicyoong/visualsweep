pub mod commands;
pub mod engine;
pub mod protocol;
pub mod sidecar;

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .run(tauri::generate_context!())
        .expect("error while running the VisualSweep application");
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn library_exposes_run_entry_point() {
        let symbol: fn() = run;
        let _ = symbol;
    }
}
