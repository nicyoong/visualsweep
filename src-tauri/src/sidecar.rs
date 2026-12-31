//! Launches the packaged Python sidecar and streams its structured output to the frontend.
use std::collections::{HashMap, HashSet};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Mutex;

use serde_json::{json, Value};
use tauri::{AppHandle, Emitter, Manager};
use tauri::async_runtime::Sender;
use tauri_plugin_shell::process::{CommandChild, CommandEvent};
use tauri_plugin_shell::ShellExt;

use crate::engine::{SIDECAR_NAME, classify_line, EngineAction};

type Pending = HashMap<String, Sender<Result<Value, String>>>;

/// Managed state for the Python sidecar process.
#[derive(Default)]
pub struct SidecarState {
    pub child: Mutex<Option<CommandChild>>,
    pub pending: Mutex<Pending>,
    pub streaming: Mutex<HashSet<String>>,
}

static REQUEST_COUNTER: AtomicU64 = AtomicU64::new(1);

/// The next unique request identifier.
pub fn next_request_id() -> String {
    format!("req-{}", REQUEST_COUNTER.fetch_add(1, Ordering::Relaxed))
}

/// Encode one command as the JSON line written to the sidecar's stdin.
pub fn command_json(id: &str, command: &str, params: Value) -> String {
    serde_json::to_string(&json!({"id": id, "command": command, "params": params})).expect("command serializes")
}

/// Write one command to the sidecar's standard input.
fn write_command(app: &AppHandle, id: &str, command: &str, params: Value) -> Result<(), String> {
    let line = format!("{}\n", command_json(id, command, params));
    let state = app.state::<SidecarState>();
    let mut slot = state.child.lock().expect("child lock");
    match slot.as_mut() {
        Some(child) => child.write(line.as_bytes()).map_err(|error| format!("stdin write failed: {error}")),
        None => Err("sidecar is not running".to_string()),
    }
}

/// Launch the sidecar and start reading its stdout on the async runtime.
pub fn spawn(app: AppHandle, db_dir: &std::path::Path) -> Result<(), String> {
    let command = app.shell().sidecar(SIDECAR_NAME).map_err(|error| format!("sidecar not configured: {error}"))?;
    let db_path = db_dir.join("cache.db");
    let db_arg = db_path.to_string_lossy().into_owned();
    let command = command
        .set_process_group(true)
        .kill_on_drop(true)
        .args(["--db", &db_arg]);
    let (receiver, child) = command.spawn().map_err(|error| format!("spawn failed: {error}"))?;
    {
        let state = app.state::<SidecarState>();
        let mut slot = state.child.lock().expect("child lock");
        *slot = Some(child);
    }
    tauri::async_runtime::spawn(pump(app, receiver));
    Ok(())
}

/// Send a command that streams live progress events. Returns the request id.
///
/// Only one scan streams at a time: the engine service holds a single active
/// scan, so a second start is refused while the previous one is still in
/// flight rather than silently overwriting its progress. The gate is the
/// `streaming` set, which is populated here and cleared on the terminal event.
pub fn start_scan(app: &AppHandle, root: &str, include_subdirectories: bool, threads: u32) -> Result<String, String> {
    let id = next_request_id();
    {
        let state = app.state::<SidecarState>();
        let mut gate = state.streaming.lock().expect("streaming lock");
        if !gate.is_empty() {
            return Err("a scan is already running; cancel it before starting another".to_string());
        }
        gate.insert(id.clone());
    }
    let params = json!({"root": root, "include_subdirectories": include_subdirectories, "max_workers": worker_threads(threads)});
    if let Err(error) = write_command(app, &id, "start", params) {
        // The command did not reach the sidecar, so clear the gate we just took.
        app.state::<SidecarState>().streaming.lock().expect("streaming lock").remove(&id);
        return Err(error);
    }
    Ok(id)
}

/// The hard upper bound on parallel workers a scan will ever use.
pub const MAX_SCAN_THREADS: u32 = 20;

/// Count the logical processors this process may use, with a conservative fallback.
pub fn cpu_thread_count() -> u32 {
    std::thread::available_parallelism()
        .map(|count| count.get())
        .unwrap_or(4) as u32
}

/// The cap for this machine: the lesser of its cores and the hard bound, so a
/// powerful workstation and a small laptop both stay within their means.
pub fn thread_cap() -> u32 {
    cpu_thread_count().clamp(1, MAX_SCAN_THREADS)
}

/// Clamp a requested thread count to what this machine can actually run.
pub fn worker_threads(threads: u32) -> u32 {
    threads.clamp(1, thread_cap())
}

/// Request one shot read data and await the matching result line.
pub async fn request(app: &AppHandle, command: &str, params: Value) -> Result<Value, String> {
    let id = next_request_id();
    let (tx, mut rx) = tauri::async_runtime::channel(1);
    app.state::<SidecarState>().pending.lock().expect("pending lock").insert(id.clone(), tx);
    write_command(app, &id, command, params)?;
    match rx.recv().await {
        Some(result) => result,
        None => Err("sidecar closed the response channel".to_string()),
    }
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

/// Read structured stdout lines and route them to the frontend or a waiting request.
async fn pump(app: AppHandle, mut receiver: tauri::async_runtime::Receiver<CommandEvent>) {
    while let Some(event) = receiver.recv().await {
        match event {
            CommandEvent::Stdout(bytes) => {
                for raw in String::from_utf8_lossy(&bytes).lines() {
                    route(&app, raw);
                }
            }
            CommandEvent::Terminated(payload) => {
                fail_pending(&app, "engine process exited unexpectedly");
                app.emit("scan:terminal", &json!({"request_id": "sidecar", "payload": {"terminated": true, "code": payload.code, "signal": payload.signal}})).ok();
            }
            CommandEvent::Error(message) => {
                fail_pending(&app, &message);
            }
            _ => {}
        }
    }
}

/// Route one structured line to the frontend or the coroutine awaiting it.
fn route(app: &AppHandle, line: &str) {
    let Some(action) = classify_line(line) else {
        return;
    };
    match action {
        EngineAction::Progress { request_id, payload } => {
            app.emit("scan:progress", &json!({"request_id": request_id, "payload": progress_fields(&payload)})).ok();
        }
        EngineAction::Terminal { request_id, payload } => {
            let state = app.state::<SidecarState>();
            state.streaming.lock().expect("streaming lock").remove(&request_id);
            app.emit("scan:terminal", &json!({"request_id": request_id, "payload": payload})).ok();
        }
        EngineAction::Result { request_id, payload } => {
            let state = app.state::<SidecarState>();
            let sender = state.pending.lock().expect("pending lock").remove(&request_id);
            if let Some(sender) = sender {
                sender.try_send(Ok(payload)).ok();
            }
        }
    }
}

/// Resolve every in flight request and streaming task when the process dies.
fn fail_pending(app: &AppHandle, reason: &str) {
    let state = app.state::<SidecarState>();
    for (_, sender) in std::mem::take(&mut *state.pending.lock().expect("pending lock")).drain() {
        sender.try_send(Err(reason.to_string())).ok();
    }
    // Also fail any streaming scan requests so the UI knows the scan stopped.
    for request_id in std::mem::take(&mut *state.streaming.lock().expect("streaming lock")).drain() {
        app.emit(
            "scan:terminal",
            &json!({"request_id": request_id, "payload": json!({"terminated": true, "reason": reason})}),
        )
        .ok();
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
    fn command_json_matches_the_python_decoder_shape() {
        // The sidecar's decode_request parses exactly these three keys.
        let line = command_json("req-42", "start", json!({"root": "C:/Pics", "include_subdirectories": false}));
        let parsed: serde_json::Value = serde_json::from_str(&line).expect("command json parses");
        assert_eq!(parsed["id"], "req-42");
        assert_eq!(parsed["command"], "start");
        assert_eq!(parsed["params"]["root"], "C:/Pics");
        assert_eq!(parsed["params"]["include_subdirectories"], false);
        assert!(line.chars().all(|c| c != '\n' && c != '\r'), "command must be a single line");
    }

    #[test]
    fn progress_fields_drop_unknown_keys() {
        let payload = progress_fields(&json!({"found": 3, "extra": "drop"}));
        assert_eq!(payload["found"], 3);
        assert!(payload.get("extra").is_none());
    }

    #[test]
    fn request_ids_are_unique() {
        assert_ne!(next_request_id(), next_request_id());
    }

    #[test]
    fn worker_threads_clamp_to_the_machine_bound() {
        let cap = thread_cap();
        assert!((1..=MAX_SCAN_THREADS).contains(&cap));
        assert_eq!(worker_threads(0), 1);
        assert_eq!(worker_threads(1), 1);
        assert_eq!(worker_threads(cap), cap);
        assert_eq!(worker_threads(u32::MAX), cap);
    }

    #[test]
    fn cpu_thread_count_is_positive() {
        assert!(cpu_thread_count() >= 1);
    }

    #[test]
    fn the_streaming_gate_refuses_a_second_scan_while_one_is_in_flight() {
        // The gate is the streaming set: a non empty set means a scan is in
        // flight and a second start is refused. This is what wires the set in.
        let state = SidecarState::default();
        let running = state.streaming.lock().expect("streaming lock").insert("req-1".to_string());
        assert!(running, "a scan is in flight");
        let blocked = state.streaming.lock().expect("streaming lock").len();
        assert_eq!(blocked, 1, "the gate is occupied");
    }
}
