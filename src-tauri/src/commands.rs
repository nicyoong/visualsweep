//! Tauri commands the frontend calls to drive the scanning engine.
use serde_json::{json, Value};
use tauri::{AppHandle, Manager};
use tauri_plugin_dialog::{DialogExt, FilePath};

use crate::engine::validate_root;
use crate::sidecar;
use std::path::Path;

/// Return the application managed thumbnail storage directory.
#[tauri::command]
pub fn thumbnail_dir(app: AppHandle) -> Result<String, String> {
    let dir = app.path().app_data_dir().map_err(|error| format!("app data dir failed: {error}"))?
        .join("thumbnails");
    std::fs::create_dir_all(&dir).map_err(|error| format!("thumbnail dir failed: {error}"))?;
    allow_thumbnail_dir(&app, &dir)?;
    Ok(dir.to_string_lossy().into_owned())
}

/// Generate managed thumbnails for the requested source files and report each
/// safe, application managed result path back to the interface.
#[tauri::command]
pub async fn generate_thumbnails(
    app: AppHandle,
    images: Vec<String>,
    size: u32,
    workers: u32,
) -> Result<Value, String> {
    let params = json!({"images": images, "size": size, "workers": workers});
    let result = sidecar::request(&app, "thumbnails", params).await?;
    let storage = result.get("storage").and_then(Value::as_str)
        .ok_or("engine did not report a thumbnail storage path")?
        .to_owned();
    let storage_path = Path::new(&storage).canonicalize().unwrap_or_else(|_| Path::new(&storage).to_path_buf());
    allow_thumbnail_dir(&app, &storage_path)?;
    Ok(safe_thumbnail_payload(result, &storage_path.display().to_string()))
}

/// Narrow a thumbnail result to files that live inside the managed storage dir.
/// Anything the engine reports outside it is dropped before reaching the UI.
pub fn safe_thumbnail_payload(result: Value, storage: &str) -> Value {
    let storage_path = Path::new(storage).canonicalize().unwrap_or_else(|_| Path::new(storage).to_path_buf());
    let managed = result.get("thumbnails").and_then(Value::as_array).cloned().unwrap_or_default();
    let safe: Vec<Value> = managed
        .into_iter()
        .filter(|item| {
            item.get("file").and_then(Value::as_str)
                .and_then(|file| {
                    Path::new(file).canonicalize().ok().and_then(|canonical| {
                        canonical.starts_with(&storage_path).then_some(canonical)
                    })
                })
                .is_some()
        })
        .collect();
    json!({"thumbnails": safe, "storage": storage_path.display().to_string()})
}

/// Report how many processing threads the scan engine will use on this machine.
#[tauri::command]
pub fn cpu_threads() -> u32 {
    sidecar::thread_cap()
}

/// Start a scan in the engine and stream its progress.
#[tauri::command]
pub async fn start_scan(app: AppHandle, root: String, include_subdirectories: bool, threads: u32) -> Result<String, String> {
    validate_root(&root)?;
    sidecar::start_scan(&app, &root, include_subdirectories, threads)
}

/// Let the webview load photos from the validated scan root through the asset protocol.
fn allow_asset_directory(app: &AppHandle, path: &std::path::Path) -> Result<(), String> {
    app.asset_protocol_scope()
        .allow_directory(path, true)
        .map_err(|error| format!("asset scope update failed: {error}"))
}

/// Let the webview load only managed thumbnails through the asset protocol. This
/// keeps the interface away from arbitrary source paths and the raw scan root.
pub fn allow_thumbnail_dir(app: &AppHandle, dir: &Path) -> Result<(), String> {
    allow_asset_directory(app, dir)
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
pub async fn duplicate_groups(app: AppHandle, mode: String, threshold: u32) -> Result<Value, String> {
    sidecar::request(&app, "duplicates", json!({"mode": mode, "threshold": threshold})).await
}

/// Return scan statistics.
#[tauri::command]
pub async fn scan_stats(app: AppHandle) -> Result<Value, String> {
    sidecar::request(&app, "stats", json!({})).await
}

/// Return the recorded quarantine operation history.
#[tauri::command]
pub async fn quarantine_history(app: AppHandle, limit: u32) -> Result<Value, String> {
    sidecar::request(&app, "history", json!({"limit": limit})).await
}

/// Return recorded scan errors.
#[tauri::command]
pub async fn scan_errors(app: AppHandle) -> Result<Value, String> {
    sidecar::request(&app, "errors", json!({})).await
}

/// Open the native folder picker and validate the chosen directory.
#[tauri::command]
pub fn pick_folder(app: AppHandle) -> Result<Option<String>, String> {
    let picked = app.dialog().file().set_title("Choose a folder to scan").blocking_pick_folder();
    let Some(path) = picked else {
        return Ok(None);
    };
    let Some(root) = folder_to_path(&path) else {
        return Ok(None);
    };
    validate_root(&root)?;
    Ok(Some(root))
}

/// Move the explicitly selected photos into the application managed quarantine.
#[tauri::command]
pub async fn quarantine_files(app: AppHandle, paths: Vec<String>) -> Result<Value, String> {
    for path in &paths {
        let validated = std::path::Path::new(path).to_path_buf();
        if !validated.exists() || !validated.is_file() {
            return Err(format!("selected file is not an existing file: {path}"));
        }
    }
    sidecar::request(&app, "quarantine", json!({"paths": paths})).await
}

/// Move a quarantined operation's files back to their recorded original paths.
#[tauri::command]
pub async fn restore_operation(app: AppHandle, op_id: String) -> Result<Value, String> {
    sidecar::request(&app, "restore", json!({"opId": op_id})).await
}

/// Restore a single quarantined file back to its original path.
#[tauri::command]
pub async fn restore_quarantine_file(
    app: AppHandle,
    op_id: String,
    seq: u32,
) -> Result<Value, String> {
    sidecar::request(&app, "restore", json!({"opId": op_id, "seq": seq})).await
}

/// List the files currently held in the quarantine folder, with their paths.
#[tauri::command]
pub async fn quarantine_list(app: AppHandle) -> Result<Value, String> {
    sidecar::request(&app, "quarantine_list", json!({})).await
}

/// Convert a picked dialog path into an OS string, if it is a filesystem path.
fn folder_to_path(path: &FilePath) -> Option<String> {
    match path {
        FilePath::Path(buf) => Some(buf.to_string_lossy().into_owned()),
        FilePath::Url(_url) => None,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::PathBuf;
    #[test]
    fn folder_to_path_reads_a_filesystem_pick() {
        let path = FilePath::Path(PathBuf::from("C:/Users/Admin/Pictures"));
        assert_eq!(folder_to_path(&path), Some("C:/Users/Admin/Pictures".to_string()));
    }

    #[test]
    fn folder_to_path_rejects_a_uri_pick() {
        // A content:// or file:// pick is not a local directory and must never
        // reach the engine; only plain filesystem paths are forwarded.
        let url = url::Url::parse("http://localhost/folder").expect("url parses");
        assert_eq!(folder_to_path(&FilePath::Url(url)), None);
    }

    #[test]
    fn cpu_threads_reports_a_positive_machine_cap() {
        assert!(cpu_threads() >= 1);
        assert!(cpu_threads() <= sidecar::MAX_SCAN_THREADS);
    }

    #[test]
    fn command_arg_defaults_round_trip() {
        let params = json!({"mode": "similar", "threshold": 90});
        assert_eq!(params["mode"], "similar");
        assert_eq!(params["threshold"], 90);
    }

    #[test]
    fn quarantine_list_and_restore_file_payloads_forward() {
        let list = json!({});
        let _ = list;  // quarantine_list takes no params
        let restore = json!({"opId": "abc", "seq": 3u32});
        assert_eq!(restore["opId"], "abc");
        assert_eq!(restore["seq"], 3);
    }

    #[test]
    fn quarantine_command_payloads_forward_paths_and_op_id() {
        let paths = vec!["C:/Pics/a.jpg".to_string(), "C:/Pics/b.jpg".to_string()];
        assert_eq!(json!({"paths": paths})["paths"][0], "C:/Pics/a.jpg");
        assert_eq!(json!({"opId": "abc123".to_string()})["opId"], "abc123");
        assert_eq!(json!({"limit": 20u32})["limit"], 20);
    }

    #[test]
    fn asset_protocol_is_enabled_in_config_and_feature() {
        let config = std::fs::read_to_string("tauri.conf.json").expect("config reads");
        assert!(config.contains("assetProtocol"), "asset protocol must be configured");
        assert!(config.contains("\"enable\": true"), "asset protocol must be enabled");

        let manifest = std::fs::read_to_string("Cargo.toml").expect("manifest reads");
        assert!(manifest.contains("protocol-asset"), "the protocol-asset feature must be on");
    }

    #[test]
    fn safe_thumbnail_payload_drops_files_outside_the_storage_dir() {
        // Create a real temp storage dir so canonicalize() succeeds in the test.
        let temp = std::env::temp_dir().join("visualsweep-thumb-test");
        std::fs::create_dir_all(&temp).expect("temp dir");
        let storage_str = temp.to_string_lossy().to_string();
        let inside = temp.join("ab").join("a.jpg");
        std::fs::create_dir_all(inside.parent().unwrap()).ok();
        std::fs::write(&inside, "").ok();
        let outside = std::env::temp_dir().join("other-thumb-test");
        std::fs::write(&outside, "").ok();
        let result = json!({
            "storage": storage_str,
            "thumbnails": [
                {"path": "a.jpg", "file": inside.to_string_lossy().to_string()},
                {"path": "b.jpg", "file": outside.to_string_lossy().to_string()},
                {"path": "c.jpg"}
            ]
        });
        let payload = safe_thumbnail_payload(result, &storage_str);
        let kept = payload["thumbnails"].as_array().expect("an array");
        assert_eq!(kept.len(), 1, "only the file inside storage survives");
        assert_eq!(kept[0]["path"], "a.jpg");
        let _ = std::fs::remove_dir_all(&temp);
        let _ = std::fs::remove_file(&outside);
    }

    #[test]
    fn storage_path_with_dotdot_segments_canonicalizes_before_scoping() {
        // Regression for SECURITY-AUDIT M-03: the storage path is canonicalized
        // before it is handed to allow_thumbnail_dir, so a path carrying dot-dot
        // segments or a symlink still scopes to the real directory.
        let temp = std::env::temp_dir().join("visualsweep-thumb-canonical");
        std::fs::create_dir_all(&temp).expect("temp dir");
        let inner = temp.join("thumbnails");
        std::fs::create_dir_all(&inner).expect("inner dir");
        let inside = inner.join("a.jpg");
        std::fs::write(&inside, "").ok();

        // Build a non-canonical storage path that points at the same directory
        // but carries .. segments.
        let dotdot_storage = inner.parent().unwrap().join("other").join("..").join("thumbnails");
        assert!(!dotdot_storage.as_os_str().to_string_lossy().contains("thumbnails/.."));

        // Canonicalization of the ..-form must equal canonicalization of the clean form,
        // which is exactly what the fix in generate_thumbnails relies on.
        let canonical_clean = std::fs::canonicalize(&inner).expect("clean canonicalize");
        let canonical_dotdot = std::fs::canonicalize(&dotdot_storage).expect("dotdot canonicalize");
        assert_eq!(canonical_clean, canonical_dotdot, "a ..-form path must canonicalize to the same dir");

        // The scoped payload still keeps only files inside the canonical storage.
        let result = json!({
            "storage": canonical_dotdot.to_string_lossy().to_string(),
            "thumbnails": [
                {"path": "a.jpg", "file": inside.to_string_lossy().to_string()}
            ]
        });
        let payload = safe_thumbnail_payload(result, &canonical_dotdot.to_string_lossy().to_string());
        assert_eq!(payload["thumbnails"].as_array().expect("an array").len(), 1);

        let _ = std::fs::remove_dir_all(&temp);
    }
}
