---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `lint_source.py` reports blockers | Source uses `useState`, `useEffect` with dependencies or a React UI kit | Host the code or refactor the blocker out, and never approximate it |
| Every bordered element is too large | The Remotion `box-sizing` rule is missing | Add `* { box-sizing: border-box; }` once to the root `index.html` `<style>` |
| The diff is off by about 0.05 SSIM | The Remotion side was rendered with different encoder settings | Render it with `Config.setVideoImageFormat("png")` and `Config.setColorSpace("bt709")` and diff again |
| Code depends on wall-clock time or the network | It cannot be driven by timeline time | Render it to a file and bring it in at the Media level |
