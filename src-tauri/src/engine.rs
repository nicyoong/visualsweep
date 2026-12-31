//! Rust side that manages the packaged Python engine sidecar process.
use std::path::Path;

use serde_json::{json, Value};

use crate::protocol::{events, parse_engine_line};

/// The base name of the packaged sidecar binary (a target triple suffix is added at bundle time).
pub const SIDECAR_NAME: &str = "visualsweep-engine";

/// How the Rust shell should react to one structured sidecar line.
pub enum EngineAction {
    /// A live progress tick for a running scan.
    Progress { request_id: String, payload: Value },
    /// A terminal event for a scan (completed or cancelled).
    Terminal { request_id: String, payload: Value },
    /// The answer to a one shot read request (status, duplicates, stats, errors).
    Result { request_id: String, payload: Value },
}

/// Classify one raw sidecar stdout line into an action.
///
/// Lines that cannot be parsed as structured JSON are ignored so a stray
/// byte burst never aborts an in flight scan.
pub fn classify_line(line: &str) -> Option<EngineAction> {
    let parsed = parse_engine_line(line.trim()).ok()?;
    let payload = parsed.data.unwrap_or(json!({}));
    let request_id = parsed.request_id;
    match parsed.event.as_str() {
        events::PROGRESS => Some(EngineAction::Progress { request_id, payload }),
        events::COMPLETED | events::CANCELLED => Some(EngineAction::Terminal { request_id, payload }),
        events::RESULT => Some(EngineAction::Result { request_id, payload }),
        _ => None,
    }
}

/// The command line arguments used to launch the packaged sidecar binary.
///
/// Kept so the arg shape is unit tested even though `sidecar::spawn` builds
/// the args inline today.
#[cfg(test)]
pub fn spawn_sidecar_args(db_path: &Path) -> Vec<String> {
    vec!["--db".to_string(), db_path.to_string_lossy().into_owned()]
}

/// Reject paths that are not existing directories before they reach the engine.
pub fn validate_root(root: &str) -> Result<std::path::PathBuf, String> {
    let path = Path::new(root);
    let canonical = path
        .canonicalize()
        .map_err(|error| format!("failed to resolve scan root: {error}"))?;
    if !canonical.is_dir() {
        return Err(format!("root is not an existing directory: {root}"));
    }
    Ok(canonical)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::PathBuf;

    #[test]
    fn classifies_progress_terminal_and_result() {
        let progress = classify_line(r#"{"request_id":"r1","event":"progress","status":"ok","data":{"found":3,"current":"a.png"}}"#);
        assert!(matches!(progress, Some(EngineAction::Progress { ref request_id, .. }) if request_id == "r1"));

        let terminal = classify_line(r#"{"request_id":"r2","event":"completed","status":"ok","data":{"scan_id":7,"cancelled":false}}"#);
        assert!(matches!(terminal, Some(EngineAction::Terminal { ref request_id, .. }) if request_id == "r2"));

        let result = classify_line(r#"{"request_id":"r3","event":"result","status":"ok","data":{"active":null}}"#);
        assert!(matches!(result, Some(EngineAction::Result { ref request_id, .. }) if request_id == "r3"));
    }

    #[test]
    fn ignores_malformed_and_unknown_lines() {
        assert!(classify_line("not json").is_none());
        let unknown = r#"{"request_id":"r","event":"error","status":"error","error":{"code":"x","message":"m"}}"#;
        assert!(classify_line(unknown).is_none());
    }

    #[test]
    fn spawn_args_carry_the_database_path() {
        let args = spawn_sidecar_args(PathBuf::from("/tmp/cache.db").as_path());
        assert_eq!(args, vec!["--db".to_string(), "/tmp/cache.db".to_string()]);
    }

    #[test]
    fn spawn_args_survive_a_spaced_and_unicode_database_path() {
        let path = PathBuf::from("C:/Program Files/VisualSweep App/Ångstrom/cache.db");
        let args = spawn_sidecar_args(path.as_path());
        // The flag and the raw path survive verbatim so the sidecar opens the right cache.
        assert_eq!(args, vec!["--db".to_string(), "C:/Program Files/VisualSweep App/Ångstrom/cache.db".to_string()]);
    }

    #[test]
    fn rejects_a_missing_root_directory() {
        assert!(validate_root("definitely/missing/path").is_err());
    }

    #[test]
    fn rejects_an_existing_file_not_a_directory() {
        let file = std::env::temp_dir().join("visualsweep-root-not-a-dir.txt");
        std::fs::write(&file, "not a directory").expect("temp file writes");
        assert!(validate_root(file.to_str().unwrap()).is_err());
        let _ = std::fs::remove_file(&file);
    }

    #[test]
    fn accepts_an_existing_directory() {
        let temp = std::env::temp_dir().join("visualsweep-root-check");
        std::fs::create_dir_all(&temp).expect("create temp dir");
        assert!(validate_root(temp.to_str().unwrap()).is_ok());
        let _ = std::fs::remove_dir_all(&temp);
    }
}
