pub mod commands;
pub mod engine;
pub mod license;
pub mod protocol;
pub mod sidecar;

use tauri::Manager;
use crate::sidecar::SidecarState;

/// The sidecar action the shell takes in response to an application lifecycle event.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SidecarPhase {
    Start,
    Stop,
}

/// Map one application lifecycle event to the sidecar action the shell should take.
pub fn sidecar_phase(event: &tauri::RunEvent) -> Option<SidecarPhase> {
    match event {
        tauri::RunEvent::Ready => Some(SidecarPhase::Start),
        tauri::RunEvent::Exit => Some(SidecarPhase::Stop),
        _ => None,
    }
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let builder = tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_dialog::init())
        .manage(SidecarState::default())
        .invoke_handler(tauri::generate_handler![
            commands::start_scan,
            commands::cancel_scan,
            commands::scan_status,
            commands::duplicate_groups,
            commands::scan_stats,
            commands::scan_errors,
            commands::pick_folder,
            commands::cpu_threads,
            commands::thumbnail_dir,
            commands::generate_thumbnails,
            commands::quarantine_files,
            commands::restore_operation,
            commands::restore_quarantine_file,
            commands::quarantine_list,
            commands::quarantine_history,
            commands::license_status,
            commands::license_fingerprint,
            commands::license_import_offline,
            commands::license_deactivate,
            commands::license_verify_key,
            commands::license_activate
        ]);

    let app = builder
        .build(tauri::generate_context!())
        .expect("error while building the VisualSweep application");

    app.run(|handle, event| {
        match sidecar_phase(&event) {
            Some(SidecarPhase::Start) => {
                if let Ok(db_dir) = handle.path().app_data_dir() {
                    let _ = std::fs::create_dir_all(&db_dir);
                    let _ = sidecar::spawn(handle.clone(), &db_dir);
                    let thumb_dir = db_dir.join("thumbnails");
                    #[allow(clippy::needless_borrow)]
                    let _ = commands::allow_thumbnail_dir(&handle, &thumb_dir);
                }
            }
            Some(SidecarPhase::Stop) => sidecar::shutdown(handle),
            None => {}
        }
    });
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn library_exposes_run_entry_point() {
        let symbol: fn() = run;
        let _ = symbol;
    }

    #[test]
    fn lifecycle_maps_ready_to_spawn_and_exit_to_shutdown() {
        assert_eq!(sidecar_phase(&tauri::RunEvent::Ready), Some(SidecarPhase::Start));
        assert_eq!(sidecar_phase(&tauri::RunEvent::Exit), Some(SidecarPhase::Stop));
        assert_eq!(sidecar_phase(&tauri::RunEvent::Resumed), None);
    }
}
