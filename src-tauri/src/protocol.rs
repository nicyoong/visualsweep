//! Structured JSON Lines protocol shared between the Rust shell and the Python sidecar.
use serde::{Deserialize, Serialize};
use serde_json::Value;

/// One command written to the sidecar's standard input.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Request {
    pub id: String,
    pub command: String,
    pub params: Value,
}

/// The error payload carried by a failed engine response.
#[derive(Debug, Clone, Deserialize)]
pub struct ErrorPayload {
    pub code: String,
    pub message: String,
}

/// One structured line read from the sidecar's standard output.
#[derive(Debug, Clone, Deserialize)]
pub struct EngineLine {
    pub request_id: String,
    pub event: String,
    pub status: String,
    #[serde(default)]
    pub data: Option<Value>,
    #[serde(default)]
    pub error: Option<ErrorPayload>,
}

/// Serialize a request into a single JSON line for the sidecar's stdin.
pub fn request_line(id: &str, command: &str, params: Value) -> String {
    serde_json::to_string(&Request {
        id: id.to_owned(),
        command: command.to_owned(),
        params,
    })
    .expect("request always serializes")
}

/// Parse one structured line from the sidecar's stdout.
pub fn parse_engine_line(line: &str) -> Result<EngineLine, serde_json::Error> {
    serde_json::from_str(line)
}

/// Engine event names streamed on the wire.
pub mod events {
    pub const STARTED: &str = "started";
    pub const PROGRESS: &str = "progress";
    pub const COMPLETED: &str = "completed";
    pub const CANCELLED: &str = "cancelled";
    pub const RESULT: &str = "result";
    pub const ERROR: &str = "error";
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn request_line_matches_python_shape() {
        let line = request_line("r1", "start", serde_json::json!({"root": "C:/Pics"}));
        let parsed: Request = serde_json::from_str(&line).expect("round trip");
        assert_eq!(parsed.id, "r1");
        assert_eq!(parsed.command, "start");
        assert_eq!(parsed.params, serde_json::json!({"root": "C:/Pics"}));
        assert_eq!(line, r#"{"id":"r1","command":"start","params":{"root":"C:/Pics"}}"#);
    }

    #[test]
    fn parse_engine_line_reads_success_and_error() {
        let ok = parse_engine_line(
            r#"{"request_id":"r2","event":"result","status":"ok","data":{"cancelled":true}}"#,
        )
        .expect("success line");
        assert_eq!(ok.event, "result");
        assert!(ok.data.is_some());
        assert!(ok.error.is_none());

        let fail = parse_engine_line(
            r#"{"request_id":"r3","event":"error","status":"error","error":{"code":"x","message":"m"}}"#,
        )
        .expect("error line");
        assert_eq!(fail.error.as_ref().unwrap().code, "x");
        assert!(fail.data.is_none());
    }

    #[test]
    fn parse_engine_line_rejects_garbage() {
        assert!(parse_engine_line("not json").is_err());
    }
}
