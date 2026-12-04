//! Launches the packaged Python sidecar and streams its structured output to the frontend.
use std::sync::Mutex;

use serde_json::{json, Value};
use tauri::{AppHandle, Emitter, Manager};
use tauri_plugin_shell::process::{CommandChild, CommandEvent};
use tauri_plugin_shell::ShellExt;

use crate::engine::{SIDECAR_NAME, classify_line, spawn_sidecar_args, EngineAction};

/// Managed state for the Python sidecar process.
#[derive(Default)]
pub struct SidecarState {
    pub child: Mutex<Option<CommandChild>>,
}

/// Launch the sidecar and start reading its stdout on the async runtime.
pub fn spawn(app: AppHandle, db_dir: &std::path::PathBuf) -> Result<(), String> {
    let command = app.shell().sidecar(SIDECAR_NAME).map_err(|error| format!("sidecar not configured: {error}"))?;
    let command = command.set_process_group(true).kill_on_drop(true).args(spawn_sidecar_args(&db_dir.join("cache.db")));
    let (receiver, child) = command.spawn().map_err(|error| format!("spawn failed: {error}"))?;
    {
        let state = app.state::<SidecarState>();
        let mut slot = state.child.lock().expect("child lock");
        *slot = Some(child);
    }
    tauri::async_runtime::spawn(pump(app, receiver));
    Ok(())
}

/// Terminate the sidecar and its process group when the application exits.
pub fn shutdown(app: &AppHandle) {
    let handle = {
        let state = app.state::<SidecarState>();
        let mut slot = state.child.lock().expect("child lock");
        slot.take()
    };
    if let Some(handle) = handle {
        handle.kill().ok();
    }
}

/// Read structured stdout lines and forward progress and terminal events.
async fn pump(app: AppHandle, mut receiver: tauri::async_runtime::Receiver<CommandEvent>) {
    while let Some(event) = receiver.recv().await {
        match event {
            CommandEvent::Stdout(bytes) => {
                for raw in String::from_utf8_lossy(&bytes).lines() {
                    if let Some(action) = classify_line(raw) {
                        forward(&app, action);
                    }
                }
            }
            CommandEvent::Terminated(payload) => {
                app.emit("scan:terminal", &json!({"request_id": "sidecar", "payload": {"terminated": true, "code": payload.code, "signal": payload.signal}})).ok();
            }
            CommandEvent::Error(message) => {
                app.emit("scan:terminal", &json!({"request_id": "sidecar", "payload": {"error": message}})).ok();
            }
            _ => {}
        }
    }
}

/// Emit one classified event onto the matching frontend channel.
fn forward(app: &AppHandle, action: EngineAction) {
    match action {
        EngineAction::Progress { request_id, payload } => {
            app.emit("scan:progress", &json!({"request_id": request_id, "payload": progress_fields(&payload)})).ok();
        }
        EngineAction::Terminal { request_id, payload } => {
            app.emit("scan:terminal", &json!({"request_id": request_id, "payload": payload})).ok();
        }
        _ => {}
    }
}

/// Narrow a progress payload to the fields the interface renders.
fn progress_fields(data: &Value) -> Value {
    json!({
        "found": data.get("found"), "processed": data.get("processed"), "cached": data.get("cached"),
        "failed": data.get("failed"), "current": data.get("current"),
    })
}
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn progress_fields_drop_unknown_keys() {
        let payload = progress_fields(&json!({"found": 3, "extra": "drop"}));
        assert_eq!(payload["found"], 3);
        assert!(payload.get("extra").is_none());
    }
}
