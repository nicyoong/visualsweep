//! Tauri commands the frontend calls to drive the scanning engine.
use serde::Deserialize;
use serde_json::{json, Value};
use tauri::AppHandle;

use crate::engine::validate_root;
use crate::sidecar;

/// Arguments for the start_scan command.
#[derive(Debug, Deserialize)]
pub struct StartScanArgs {
    pub root: String,
    #[serde(default = "default_true")]
    pub include_subdirectories: bool,
}

/// Arguments for the duplicate_groups command.
#[derive(Debug, Deserialize)]
pub struct DuplicateArgs {
    #[serde(default = "default_mode")]
    pub mode: String,
    #[serde(default = "default_threshold")]
    pub threshold: u32,
}

fn default_true() -> bool {
    true
}
fn default_mode() -> String {
    "similar".to_string()
}
fn default_threshold() -> u32 {
    90
}

/// Build the start command parameters.
pub fn start_params(args: &StartScanArgs) -> Value {
    json!({"root": args.root, "include_subdirectories": args.include_subdirectories})
}

/// Build the duplicate groups parameters.
pub fn duplicate_params(args: &DuplicateArgs) -> Value {
    json!({"mode": args.mode, "threshold": args.threshold})
}

/// Start a scan in the engine and stream its progress.
#[tauri::command]
pub async fn start_scan(app: AppHandle, args: StartScanArgs) -> Result<String, String> {
    validate_root(&args.root)?;
    sidecar::start_scan(&app, &args.root, args.include_subdirectories)
}

/// Ask the engine to stop the active scan.
#[tauri::command]
pub async fn cancel_scan(app: AppHandle) -> Result<Value, String> {
    sidecar::request(&app, "cancel", json!({})).await
}

/// Report the active scan counters.
#[tauri::command]
pub async fn scan_status(app: AppHandle) -> Result<Value, String> {
    sidecar::request(&app, "status", json!({})).await
}

/// Return the duplicate groups found in the cache.
#[tauri::command]
pub async fn duplicate_groups(app: AppHandle, args: DuplicateArgs) -> Result<Value, String> {
    sidecar::request(&app, "duplicates", duplicate_params(&args)).await
}

/// Return scan statistics.
#[tauri::command]
pub async fn scan_stats(app: AppHandle) -> Result<Value, String> {
    sidecar::request(&app, "stats", json!({})).await
}

/// Return recorded scan errors.
#[tauri::command]
pub async fn scan_errors(app: AppHandle) -> Result<Value, String> {
    sidecar::request(&app, "errors", json!({})).await
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn start_params_shape() {
        let args = StartScanArgs { root: "C:/Pics".into(), include_subdirectories: false };
        assert_eq!(start_params(&args), json!({"root": "C:/Pics", "include_subdirectories": false}));
    }

    #[test]
    fn duplicate_params_shape() {
        let args = DuplicateArgs { mode: "exact".into(), threshold: 85 };
        assert_eq!(duplicate_params(&args), json!({"mode": "exact", "threshold": 85}));
    }
}
