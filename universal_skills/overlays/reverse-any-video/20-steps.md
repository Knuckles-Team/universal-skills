---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `reverse start` refuses | Reverse is a Pro feature and the account is not on Pro | Give the person the printed upgrade link and its `fix` command to run themselves, then start again |
| A cut lands a frame late | The time was rounded to milliseconds | Write the time as frame divided by fps, rounded down, such as `2.766666` for frame 83 at 30 fps |
| The cloud render fails | The rate is fractional or the frame is not 16:9, 9:16 or 1:1 | Tell the person why and render locally with `npx hyperframes render -o <out>` in the foreground |
