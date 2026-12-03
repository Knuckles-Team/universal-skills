---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| The call is refused for a missing sign-in | The person is not logged in | Tell them in one line that sign-in is free and ask them to run `npx hyperframes auth login` in the prompt |
| A paid call is refused over the limit | The credit limit in `.hyperframes/credit-limit.json` would be exceeded | Say what does not fit, ask before dropping it, and run the `billing` command the refusal names only after the person does |
| `heygen` is not found | The HeyGen CLI is not installed | Give the install link from `references/heygen.md` and wait until the person says it is installed |
