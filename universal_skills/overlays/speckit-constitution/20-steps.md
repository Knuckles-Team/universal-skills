---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `resolve-template.sh` is missing or exits non-zero | `.specify/scripts/` is absent or the template name is wrong | Read `.specify/templates/constitution-template.md` directly and confirm the file exists with `ls .specify/templates/` |
| Placeholders remain after drafting | A value was not derived from the repository or the user input | Re-run `grep -n '\[[A-Z_]*\]' .specify/memory/constitution.md`, fill each hit from repo facts, and mark genuinely unknown values `TODO(<FIELD>)` with a reason |
| `pipelines-hook spec-standard` fails the constitution check | The file is not at `.specify/memory/constitution.md` | Move the file to that exact path and confirm with `ls .specify/memory/constitution.md` |
