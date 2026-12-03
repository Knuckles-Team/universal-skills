---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `check` reports an unresolved `sceneId` | The id does not match a scene's `data-composition-id` | Correct the id in the island or add `startTime` and `endTime` |
| A fragment is rejected | It is an offset inside the slide, not an absolute time | Use absolute timeline times within the slide's start and end |
| An MP4 render shows one scene | `render` keeps only the first scene of a deck | Use `snapshot --at` for stills and `present` for the deck |
| Clicks do nothing on a slide | A hidden stacked slide swallows them | Set `opacity: 0`, `visibility: hidden` and `pointer-events: none` together on hidden slides |
