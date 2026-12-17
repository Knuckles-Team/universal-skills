# Project videos from data

A project video makes a stranger understand, in 45 to 60 seconds, what the
project is for, one real thing it does, and how to start. One central driver
renders it; a repository adds at most one small optional story file.

## Structure (four scenes, one idea each)

1. **The problem** - one sentence a stranger agrees with, and three cards that
   show the scattered situation.
2. **In action** - one real question, the real call or commands, the real
   output. For a connector: a question the connector serves today, its actual
   tools (names come from its MCP list) and its read-only marks. The run is
   captured by `scripts/capture_demo.py`; the video paints exactly what ran.
3. **How it fits** - four cards in a row (who asks, the door, the connector or
   engine, the source) and three fact cards (read-only count, what needs a key,
   what needs approval), all from the repository's facts.
4. **Start** - the install command and what it printed in a fresh environment,
   the next step, and the links, each of which must answer.

Layout rules: the content area is full; captions are one steady band, one
sentence at a time, no word highlighting; the shared design tokens and the
project icon set the look; no music.

## Where the data comes from

| Item | Source |
|---|---|
| Tool names, count, read-only marks, arguments | the connector's own MCP tool list (`repo_video.py facts`) |
| Credentials | the README configuration table |
| Install line and its output | the README, run in a fresh environment (`capture_demo.py install`) |
| Real output | `capture_demo.py mcp`, `python` or `command` |
| Words | the optional story file; counts are placeholders such as `{tool_count_words}` |

## The one optional file

`docs/video.yml` (or a central catalogue entry): the narration sentences with
their scene, the three problem cards, the question and which captured call
answers it. A repository without one gets no video until it has a captured
demo; nothing else is added to the repository: no spec family, script, test or
digest file. The README carries an empty marked block that the publisher fills
after the release asset answers.

## Gates

Text gates (before any render time): RETIRED_NAME, JARGON, READING_LEVEL,
UNGROUNDED (numbers, tool names, links), DEAD_LINK, CODE_NOT_RUN.
Frame gates (on the painted page and its pixels): EMPTY_FRAME, CLIPPED,
OVERLAP, HALF_FADED, STALE_FRAME, REPEATED_VIEW.
A human review of the readable contact sheet by someone other than the author
is still required before a release; the gates make that review about meaning,
not about layout.
