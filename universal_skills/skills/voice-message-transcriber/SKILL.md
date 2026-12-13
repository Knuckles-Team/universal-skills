---
name: voice-message-transcriber
description: >-
  Detects new local voice notes or audio files, triggers Whisper transcriptions, and prepares structured text outputs for conversational agent consumption.
metadata:
  version: '1.9.0'
  spec_digest: 'f3b69ebc4066fa56a18ef4c9208ef94019528782cd3dbfa961202dd500e4dfaf'
  version: '1.9.0'
  skill_type: workflow
  domain: ops-workflows
  agent: operations_coordinator
  team_config:
    name: operations_team
    task_pattern: operational process coordination
    execution_mode: sequential
    specialist_ids:
      - intake-agent
      - processor-agent
    tool_assignments:
      intake-agent: [graph_query, nc_files]
      processor-agent: [graph_analyze, document_tools]
  tags: ['voice', 'audio', 'transcription', 'whisper', 'speech-to-text', 'audio-transcriber-mcp']
  concept: CONCEPT:KG-2.12
---

# Voice Message Transcriber Workflow

**CONCEPT:KG-2.12**

Detects new local voice notes or audio files, triggers Whisper transcriptions, and prepares structured text outputs for conversational agent consumption.

<!-- spec:begin -->
## Goal

Detects new local voice notes or audio files, triggers Whisper transcriptions, and prepares structured text outputs for conversational agent consumption.

## Steps

1. Transcribe the audio with `transcribe_audio`.
   - Run: `transcribe_audio`
   - Verify: `raw_transcript` is non-empty.
2. Show the transcript to the user and ask about translate, format or route.
   - Run: `target_agent`
   - Verify: `target_agent` or the chosen action is recorded.
3. Persist results with `graph_write` as typed nodes and edges.
   - Run: `graph_write`
   - Verify: A `graph_query` lookup of the new nodes returns the persisted records.

## Outputs

- A `graph_query` lookup of the new nodes returns the persisted records.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `raw_transcript` is non-empty | Confirm the audio plays and set the language option, and call again. |
| Step 2 fails | The check did not hold: `target_agent` or the chosen action is recorded | Ask the user again for the target agent. |
| Step 3 fails | The check did not hold: A `graph_query` lookup of the new nodes returns the persisted records | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 0: Audio Transcriber Mcp
**Agent**: `intake-agent`
**Tools**: `graph_query, nc_files`

Transcribe an audio file or capture live microphone input using the transcribe_audio tool.
Expected: `raw_transcript`

### Step 1: User Interaction
**Agent**: `processor-agent`
**Tools**: `graph_analyze, document_tools`

Present the raw transcript to the user. Ask if they want to translate it, format it, or route it directly to another specialist agent for text response.
Expected: `structured_transcript, target_agent`

### Step 2: KG Persistence [depends_on: user-interaction]
**Agent**: `processor-agent`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `transcribe_audio` fails to open the file | Wrong path or unsupported format | Check the path with `ls` and convert with `ffmpeg -i <file> out.wav`, and call again. |
| Transcript is empty | Silent audio or wrong language | Confirm the audio plays and set the language option, and call again. |
| Routing target missing | User did not choose | Ask the user again for the target agent. |

## Output
- Voice Message Transcriber results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Human Oversight Required
✅ Critical decisions require human review and approval.

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — Audio Transcriber Mcp; Step 1 — User Interaction
- **After level 0:** Step 2 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
