---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| The catalog finds nothing | The query is not in English or the `words` tier lacks the term | Rephrase in English, or offer `--on-device` after telling the person about the ~33 MB download |
| `add` fails offline | `add` needs the network even for a cached item | Reconnect and re-run `npx hyperframes add <name> --json`, since search alone works offline |
| Two items collide | Their ids were renamed or unprefixed | Restore the prefixed ids the installed source shipped with |
| Nothing fits the effect | The registry has no matching item | Run the pre-filled `npx hyperframes feedback --search-miss` line from the catalog output, then hand-build |
