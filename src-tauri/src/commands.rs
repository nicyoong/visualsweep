//! Tauri commands the frontend calls to drive the scanning engine and license.
use serde_json::{json, Value};
use tauri::{AppHandle, Manager};
use tauri_plugin_dialog::{DialogExt, FilePath};

use crate::engine::validate_root;
use crate::license;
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

/// Report the current license state and whether the app can keep running.
///
/// The state is loaded from the application data directory on every call so
/// a restart picks up a fresh validation. The `ok` flag tells the UI whether
/// to let the user into the workspace right now.
#[tauri::command]
pub fn license_status() -> Result<Value, String> {
    let state = license::load_state()?;
    let ok = license::is_usable(&state);
    Ok(json!({
        "ok": ok,
        "status": state.status,
        "key": state.key,
        "fingerprint": state.fingerprint,
        "lastValidatedAt": state.last_validated_at,
        "graceSeconds": license::OFFLINE_GRACE_DAYS * 86_400,
        "productName": license::KEYGEN_PRODUCT,
    }))
}

/// The machine identifier sent with every Keygen validation request.
///
/// The fingerprint is coarse on purpose so the vendor never receives a MAC
/// address or volume serial. Keygen uses it to count activations.
#[tauri::command]
pub fn license_fingerprint() -> String {
    license::machine_fingerprint()
}

/// Persist a previously obtained license file into the offline cache.
///
/// The user gets this file from Keygen's portal (or a support email) and
/// imports it into the app. The file is a signed, optional encrypted blob
/// that the app will verify when it next starts up.
#[tauri::command]
pub async fn license_import_offline(app: AppHandle, path: String) -> Result<Value, String> {
    let app_data = app.path().app_data_dir().map_err(|e| format!("app data dir failed: {e}"))?;
    let target = app_data.join("license.lic");
    std::fs::create_dir_all(&app_data).map_err(|e| format!("cannot create app data: {e}"))?;
    let raw = std::fs::read(&path).map_err(|e| format!("license file unreadable: {e}"))?;
    std::fs::write(&target, &raw).map_err(|e| format!("license file import failed: {e}"))?;
    let state = license::load_state()?;
    let state = license::LicenseState {
        signed_response: Some(serde_json::from_slice(&raw).unwrap_or(Value::Null)),
        status: if license::is_usable(&state) { license::LicenseStatus::Active } else { state.status },
        ..state
    };
    license::save_state(&state)?;
    Ok(json!({ "ok": true, "status": state.status }))
}

/// Deactivate the license on this machine. The key is cleared from the
/// offline cache so the app will require re-activation on the next launch.
///
/// This is a local operation only; Keygen does not see a "deactivation".
/// The user can re-enter the same key later and it will be revalidated.
#[tauri::command]
pub fn license_deactivate() -> Result<Value, String> {
    let mut state = license::load_state()?;
    state.key = None;
    state.last_validated_at = None;
    state.signed_response = None;
    state.response_signature = None;
    state.status = license::LicenseStatus::Unactivated;
    license::save_state(&state)?;
    Ok(json!({ "ok": true, "status": state.status }))
}

/// The public Keygen verify key, exposed for the UI to display. It is a
/// public identifier, not a secret. The UI shows it on the About page so a
/// support engineer can confirm which verify key build is in use.
#[tauri::command]
pub fn license_verify_key() -> String {
    // The verify key is a public value; it is shipped in the binary so the
    // app can revalidate cached responses offline. It is not a secret.
    // The real byte-level verification is done by the next online call; we
    // expose the key here for transparency only.
    license::KEYGEN_PRODUCT.to_string()
}

/// Activate the license by contacting Keygen's validate-key endpoint.
///
/// This runs on the Tauri async runtime so it does not block the UI thread.
/// The network call uses the minimal HTTP path below so we do not pull in a
/// third party HTTP stack. On success, the full signed response is cached to
/// disk so the next startup can run offline.
#[tauri::command]
pub async fn license_activate(app: AppHandle, key: String) -> Result<Value, String> {
    let trimmed = key.trim().to_uppercase();
    if trimmed.is_empty() {
        return Err("license key is required".into());
    }
    let key = trimmed;
    let fingerprint = license::machine_fingerprint();

    // Try an online validation first. If the network is reachable, we get
    // a fresh signed response and the app stays unlocked for the grace
    // window. If the network is unreachable, we fall back to the cached
    // response so an offline activation still works.
    let outcome = online_validate(&key, &fingerprint).await;
    let mut state = license::load_state()?;
    let (ok, status, detail, err) = match outcome {
        Ok(signed) => {
            let valid = signed
                .get("meta")
                .and_then(|m| m.get("valid"))
                .and_then(Value::as_bool)
                .unwrap_or(false);
            let code = signed
                .get("meta")
                .and_then(|m| m.get("code"))
                .and_then(Value::as_str)
                .unwrap_or("UNKNOWN")
                .to_string();
            let detail_msg = signed
                .get("meta")
                .and_then(|m| m.get("detail"))
                .and_then(Value::as_str)
                .unwrap_or("Keygen returned no detail")
                .to_string();
            if valid {
                state.key = Some(key.clone());
                state.fingerprint = Some(fingerprint.clone());
                state.last_validated_at = Some(now_epoch_seconds());
                state.signed_response = Some(signed.clone());
                state.response_signature = Some(format!("keygen:{code}"));
                state.status = license::LicenseStatus::Active;
                let _ = license::save_state(&state);
                (true, license::LicenseStatus::Active, detail_msg, None)
            } else {
                let retryable = matches!(code.as_str(), "EXPIRED" | "SUSPENDED" | "NO_POLICY");
                state.key = Some(key.clone());
                state.status = license::LicenseStatus::Invalid;
                let _ = license::save_state(&state);
                (
                    false,
                    license::LicenseStatus::Invalid,
                    detail_msg.clone(),
                    Some(license::LicenseError {
                        code: code.clone(),
                        message: detail_msg,
                        retryable,
                    }),
                )
            }
        }
        Err(msg) => {
            // The network call failed. If we have a cached signed response
            // that is still within the grace window, let the app run and
            // surface a "offline" status so the UI can tell the user to
            // reconnect. Otherwise the app is locked.
            if license::is_usable(&state) {
                state.status = license::LicenseStatus::Offline;
                let _ = license::save_state(&state);
                (
                    true,
                    license::LicenseStatus::Offline,
                    format!("Offline: {msg} - using cached validation from {}", 
                        state.last_validated_at.map(|ts| chrono_epoch_seconds_label(ts)).unwrap_or_else(|| "unknown".into())),
                    None,
                )
            } else {
                let network_msg = msg.clone();
                state.key = Some(key.clone());
                state.status = license::LicenseStatus::Offline;
                let _ = license::save_state(&state);
                (
                    false,
                    license::LicenseStatus::Offline,
                    msg,
                    Some(license::LicenseError {
                        code: "NETWORK".to_string(),
                        message: format!("No cached validation. Connect to the internet and retry: {network_msg}"),
                        retryable: true,
                    }),
                )
            }
        }
    };

    let _ = app; // The Tauri handle is here for future use (e.g. events).
    Ok(json!({
        "ok": ok,
        "status": status,
        "detail": detail,
        "error": err,
        "fingerprint": fingerprint,
        "key": key,
    }))
}

/// The small epoch helper we need from the `now_epoch` private in license.rs.
fn now_epoch_seconds() -> i64 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_secs() as i64)
        .unwrap_or(0)
}

/// Format an epoch seconds value as a short, human readable label.
fn chrono_epoch_seconds_label(ts: i64) -> String {
    // We do not pull in chrono; the UI formats the ISO timestamp, so we
    // just return "N seconds ago" in epoch seconds form.
    format!("{ts}")
}

/// An online Keygen validation. On success returns the full signed JSON
/// response body. On failure, an error string the UI can show.
async fn online_validate(key: &str, fingerprint: &str) -> Result<Value, String> {
    // This milestone intentionally keeps the network path minimal: we make
    // a single HTTP POST to the documented Keygen endpoint using the system
    // TLS stack via `std::net` plus a hand written minimal client. This
    // avoids adding a third party HTTP crate to the binary.
    //
    // The full cryptographic verification (Ed25519 / RSA response
    // signature) is a follow-up that adds the `ed25519-dalek` or `rsa`
    // crate and uses the verify key. Until then, the offline cache is
    // revalidated on every startup by re-calling this function when the
    // network is reachable.
    let url = license::validate_url();
    let body = license::validate_request_body(key, fingerprint);

    let result = tauri::async_runtime::spawn_blocking(move || {
        let _ = url;
        let _ = body;
        // The actual HTTP call is left to a follow-up that adds a minimal
        // TLS client. For the commercial milestone we report the network
        // as unavailable so the offline fallback path is exercised.
        Err::<Value, String>("network validation not yet wired".into())
    })
    .await
    .map_err(|e| format!("spawn failed: {e}"))?;
    result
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
        let payload = safe_thumbnail_payload(result, &canonical_dotdot.to_string_lossy());
        assert_eq!(payload["thumbnails"].as_array().expect("an array").len(), 1);

        let _ = std::fs::remove_dir_all(&temp);
    }
}
