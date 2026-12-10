# US-VOICE-MESSAGE-TRANSCRIBER — Detect, transcribe, and prepare voice notes

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/voice-message-transcriber/`
Part: skills.library — Skill library
Depends-on: intake-agent, processor-agent (specialist agents with tools).
Code: `tests/test_voice_message_transcriber.py`

## User Scenarios & Testing

### User Story 1 - Transcribe voice notes and prepare structured text output (Priority: P1)

An operations coordinator needs to detect new local voice notes or audio files, trigger Whisper transcriptions, and prepare structured text outputs for conversational agent consumption.

**Acceptance Scenarios**.

1. **Given** an audio file or microphone input, **When** the coordinator loads voice-message-transcriber, **Then** it transcribes the audio (transcribe_audio, returns raw_transcript non-empty), shows the transcript to the user and asks about translate/format/route (target_agent or chosen action recorded), and persists results with graph_write as typed nodes (graph_query lookup returns persisted records).

## Edge Cases

- Transcription fails: retry with different audio source.
- Audio file not found: ask user for a different file.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes three steps across two specialist agents. Rows: `US-VOICE-MESSAGE-TRANSCRIBER-R001`, `US-VOICE-MESSAGE-TRANSCRIBER-R001.1` to `.3`.
- **FR-002**: The workflow enforces transcript validation (non-empty). Rows: `US-VOICE-MESSAGE-TRANSCRIBER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-VOICE-MESSAGE-TRANSCRIBER-R003`.

## Success Criteria

- **SC-001**: The workflow transcribes, shows, and persists. Rows: `US-VOICE-MESSAGE-TRANSCRIBER-R001.1` through `.3`.
- **SC-002**: Transcript is non-empty after transcription. Rows: `US-VOICE-MESSAGE-TRANSCRIBER-R002`.

## Assumptions

- The operations-coordinator agent is available.
- transcribe_audio (audio-transcriber-mcp) is accessible.

## Why a new spec

No spec owns the voice-message-transcriber workflow that transcribes voice notes and prepares structured text.

## Scope and interfaces

In scope: the voice-message-transcriber workflow skill and its three steps across two specialist agents.

Out of scope: the individual audio files, the Whisper transcription engine, and the graph database.
