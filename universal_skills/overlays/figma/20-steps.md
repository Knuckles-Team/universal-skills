---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `BAD_TOKEN` (401) | The token expired or was revoked | Ask the person to create a new personal access token and set it themselves |
| `FORBIDDEN` (403) | A scope is missing or the file is not visible | Read the missing scope from the message and ask the person to regrant it |
| `RATE_LIMITED` (429) | Too many nodes in one call | Wait a minute or import fewer nodes per call |
| An unknown token stays a literal marked `data-figma-unresolved` | The library's tokens were not imported | Run `npx hyperframes figma tokens <libraryFileKey>` and re-import the component |
