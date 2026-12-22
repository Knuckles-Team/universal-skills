# Test contract — US-COMPARATIVE-ANALYSIS

Governing spec: [spec.md](spec.md). A text test reads the skill file. A served test runs the skill's scripts against a stub engine.

## Row test entries

- `US-COMPARATIVE-ANALYSIS-R001.1`: `tests/test_comparative_analysis.py::test_step_one_pins_each_subject_and_opens_one_comparison` (L2, planned).
  - Fixture: one local repository, one public repository and one closed product over a stub engine.
  - Asserts: each subject has a revision; the op `open` is sent once with six levels.
  - Negative: a request with no local subject stops and asks for it; an unknown level name surfaces the engine refusal INVALID_ARGUMENT and no comparison is opened.
- `US-COMPARATIVE-ANALYSIS-R001.2`: `tests/test_comparative_analysis.py::test_code_level_uses_the_graph_and_says_when_it_is_not_available` (L2, planned).
  - Fixture: one public repository and one closed product over a stub engine.
  - Asserts: one ingest names the pinned commit; the closed product reads `closed_source`.
  - Negative: a failed ingest reads `not_measured` and never a guess.
- `US-COMPARATIVE-ANALYSIS-R001.3`: `tests/test_comparative_analysis.py::test_spec_level_sends_features_without_a_class` (L1, planned).
  - Fixture: three document pages with five features.
  - Asserts: five findings are sent; none holds a class.
  - Negative: a feature without a page reference is not sent.
- `US-COMPARATIVE-ANALYSIS-R001.4`: `tests/test_comparative_analysis.py::test_vendor_numbers_are_labelled_and_never_ranked` (L1, planned).
  - Fixture: two equal receipts, one receipt on other hardware and one vendor page.
  - Asserts: the pair is sent with both digests; the vendor value has its label.
  - Negative: unequal hardware gives no value for the comparison.
- `US-COMPARATIVE-ANALYSIS-R002`: `tests/test_comparative_analysis.py::test_claims_without_a_source_are_removed_and_a_sample_is_checked_again` (L1, planned).
  - Fixture: twenty claims, one without a source and one whose page no longer states it.
  - Asserts: eighteen claims are sent; the counts are one missing and one removed.
  - Negative: a claim from memory has no source and is not sent.
- `US-COMPARATIVE-ANALYSIS-R003`: `tests/test_comparative_analysis.py::test_the_report_shows_the_licence_verdict_and_proposals_name_no_product` (L1, planned).
  - Fixture: three gaps with the three verdicts.
  - Asserts: each gap shows its verdict; the blocked one offers no proposal.
  - Negative: a proposal text with a product name is rewritten before review.
- `US-COMPARATIVE-ANALYSIS-R004`: `tests/test_comparative_analysis.py::test_the_report_is_rendered_from_the_sealed_record` (L2, planned).
  - Fixture: a sealed record with three subjects over a stub engine.
  - Asserts: each matrix cell of the report equals the record; each source has a date.
  - Negative: an unsealed record gives no report; a seal with a pending level surfaces COMPARISON_LEVEL_PENDING and names the level.
- `US-COMPARATIVE-ANALYSIS-R005`: `tests/test_comparative_analysis.py::test_no_gap_is_proposed_without_a_person` (L2, planned).
  - Fixture: three gaps and one person who proposes one of them.
  - Asserts: one review is sent with three decisions; no spec file changes.
  - Negative: a run with no person ends with the gaps open; a review sent by an agent surfaces ACCESS_DENIED and files nothing.
- `US-COMPARATIVE-ANALYSIS-R006`: `tests/test_comparative_analysis.py::test_a_second_run_reads_only_the_affected_dimensions` (L2, planned).
  - Fixture: a sealed comparison of two subjects, a new release of one of them, and an own cited row with a changed status.
  - Asserts: only the affected dimensions are read again; the report opens with the changes.
  - Negative: no new release and no changed status give one line and no page read; a second scheduled run on day 6 does not start.
- `US-COMPARATIVE-ANALYSIS-R007.1`: `tests/test_comparative_analysis.py::test_the_parts_cover_each_subject_and_level_once_over_one_comparison` (L2, planned).
  - Fixture: four subjects over a stub engine, once with a host that starts agents and once without.
  - Asserts: one `open` op is sent in both cases; the parts are equal.
  - Negative: a subject path that does not exist stops the run with a question.
- `US-COMPARATIVE-ANALYSIS-R007.2`: `tests/test_comparative_analysis.py::test_each_repository_gets_one_ingest` (L2, planned).
  - Fixture: two repositories and one closed product.
  - Asserts: two ingests are asked for; the product gets its reason.
  - Negative: a failed ingest does not stop the other one.
- `US-COMPARATIVE-ANALYSIS-R007.3`: `tests/test_comparative_analysis.py::test_a_part_sends_only_findings_of_its_subject_and_no_score` (L2, planned).
  - Fixture: three subjects, one with a security finding, and one page that cannot be read.
  - Asserts: each batch names one subject; the security finding is at the architecture level; the unread page gives a reason.
  - Negative: a finding for another subject or a score is not sent.
- `US-COMPARATIVE-ANALYSIS-R007.4`: `tests/test_comparative_analysis.py::test_licence_and_receipts_are_read_for_every_subject` (L2, planned).
  - Fixture: three subjects, one without a licence.
  - Asserts: three licence findings are sent, one of them empty; vendor numbers have their label.
  - Negative: a missing licence is sent as missing and never guessed.
- `US-COMPARATIVE-ANALYSIS-R007.5`: `tests/test_comparative_analysis.py::test_the_seal_waits_for_every_part` (L2, planned).
  - Fixture: five parts, one of which ends with a reason.
  - Asserts: the seal is sent after the fifth part ended.
  - Negative: a part that is still open blocks the seal and is named; a seal that the engine refuses with COMPARISON_LEVEL_PENDING renders no report.
- `US-COMPARATIVE-ANALYSIS-R007.6`: `tests/test_comparative_analysis.py::test_a_run_without_a_person_leaves_gaps_open_and_no_files` (L2, planned).
  - Fixture: a sealed comparison with two gaps and no person.
  - Asserts: no review op is sent; the temporary directory is gone.
  - Negative: an agent that tries to review is refused; that refusal is ACCESS_DENIED, and the gaps stay open.
- `US-COMPARATIVE-ANALYSIS-R007.7`: `tests/test_comparative_analysis.py::test_three_subjects_end_in_one_sealed_report` (L3, planned).
  - Fixture: three other subjects, one of them a closed product.
  - Asserts: one sealed record, one report and open gaps.
  - Negative: a run that opens two comparisons fails the test.
- `US-COMPARATIVE-ANALYSIS-R008`: `tests/test_comparative_analysis.py::test_a_failed_part_is_tried_once_and_named_in_the_report` (L2, planned).
  - Fixture: one part that fails twice and one that fails once.
  - Asserts: the first is named in the report; the second succeeds.
  - Negative: a spent budget ends the open parts with a reason.
- `US-COMPARATIVE-ANALYSIS-R009`: `tests/test_comparative_analysis.py::test_one_agent_and_many_give_equal_reports` (L2, planned).
  - Fixture: one set of findings sent by one agent and by three.
  - Asserts: the two reports are equal byte for byte.
  - Negative: a report with a value that is not in the record fails the test.
- `US-COMPARATIVE-ANALYSIS-R010`: `tests/test_comparative_analysis.py::test_the_catalog_holds_one_comparison_skill_with_every_old_step` (L1, planned).
  - Fixture: the skill catalog and the table of old steps.
  - Asserts: no file outside `specs/` names the old skill; each old step has its new place in `SKILL.md`.
  - Negative: a second comparison skill in the catalog fails the test.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-COMPARATIVE-ANALYSIS-R001.1` | US-COMPARATIVE-ANALYSIS-R001.1 (no local subject stops the run with a question) | US-COMPARATIVE-ANALYSIS-R001.1 (an engine that cannot be reached stops the run and says so) | n/a: one run opens one comparison | US-COMPARATIVE-ANALYSIS-R001.1 (a stopped run leaves an open comparison that can be resumed) | US-COMPARATIVE-ANALYSIS-R001.1 (the comparison id is reused on a resumed run) | US-COMPARATIVE-ANALYSIS-R001.1 (33 subjects are refused) | US-COMPARATIVE-ANALYSIS-R001.1 (the caller sees only repositories it may read) | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R001.2` | US-COMPARATIVE-ANALYSIS-R001.2 (a commit that does not exist stops the subject with a clear text) | US-COMPARATIVE-ANALYSIS-R001.2 (a failed ingest marks the level as not measured) | n/a: ingests of different subjects are independent | US-COMPARATIVE-ANALYSIS-R001.2 (the other levels go on when this level fails) | US-COMPARATIVE-ANALYSIS-R001.2 (an ingested commit is not ingested twice) | US-COMPARATIVE-ANALYSIS-R001.2 (an ingest that runs over 30 min marks the level as not measured) | US-COMPARATIVE-ANALYSIS-R001.2 (a private repository is ingested only with the caller's own access) | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R001.3` | US-COMPARATIVE-ANALYSIS-R001.3 (a page with no feature gives no finding) | US-COMPARATIVE-ANALYSIS-R001.3 (a page that cannot be read marks the level as refused by its source) | n/a: pages are read in one run | US-COMPARATIVE-ANALYSIS-R001.3 (read pages are kept when a later page fails) | US-COMPARATIVE-ANALYSIS-R001.3 (the same page gives the same finding ids) | US-COMPARATIVE-ANALYSIS-R001.3 (at most 200 pages a subject) | US-COMPARATIVE-ANALYSIS-R001.3 (only public pages and the caller's own documents are read) | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R001.4` | US-COMPARATIVE-ANALYSIS-R001.4 (a receipt with other conditions is not paired) | US-COMPARATIVE-ANALYSIS-R001.4 (no receipt marks the level as not measured) | n/a: receipts do not change | US-COMPARATIVE-ANALYSIS-R001.4 (the other levels go on when this level fails) | US-COMPARATIVE-ANALYSIS-R001.4 (the same receipts give the same findings) | US-COMPARATIVE-ANALYSIS-R001.4 (one lookup for each capability) | US-COMPARATIVE-ANALYSIS-R001.4 (a receipt of another tenant is not found) | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R002` | US-COMPARATIVE-ANALYSIS-R002 (a claim without a source is removed) | US-COMPARATIVE-ANALYSIS-R002 (a page that is gone removes its claims in the sample) | n/a: one process checks the sample | US-COMPARATIVE-ANALYSIS-R002 (a claim that fails does not stop the others) | US-COMPARATIVE-ANALYSIS-R002 (the sample is chosen from the claim digest, so a repeat checks the same) | US-COMPARATIVE-ANALYSIS-R002 (each page read stops after 20 s) | n/a: only pages already read are opened again | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R003` | US-COMPARATIVE-ANALYSIS-R003 (a gap without a verdict is shown as blocked) | US-COMPARATIVE-ANALYSIS-R003 (an engine without the verdict shows blocked) | n/a: a pure render | n/a: the render writes one file | US-COMPARATIVE-ANALYSIS-R003 (the same gaps give the same text) | US-COMPARATIVE-ANALYSIS-R003 (at most 200 gaps, with the count of the rest) | n/a: the report shows only what the caller may read | n/a: a sealed verdict never changes |
| `US-COMPARATIVE-ANALYSIS-R004` | US-COMPARATIVE-ANALYSIS-R004 (an unsealed record gives no report) | US-COMPARATIVE-ANALYSIS-R004 (no engine gives no report and says so) | US-COMPARATIVE-ANALYSIS-R004 (a changed record is read again before the render) | US-COMPARATIVE-ANALYSIS-R004 (a failed render leaves the sealed record) | US-COMPARATIVE-ANALYSIS-R004 (the same record gives the same report) | US-COMPARATIVE-ANALYSIS-R004 (at most 2,000 capabilities) | US-COMPARATIVE-ANALYSIS-R004 (the report shows only what the caller may read) | US-COMPARATIVE-ANALYSIS-R004 (a record of another schema revision is refused by the reader) |
| `US-COMPARATIVE-ANALYSIS-R005` | US-COMPARATIVE-ANALYSIS-R005 (a decline without a reason is asked again) | US-COMPARATIVE-ANALYSIS-R005 (no engine keeps the gaps open) | US-COMPARATIVE-ANALYSIS-R005 (the engine lets one review win) | US-COMPARATIVE-ANALYSIS-R005 (the review is sent whole or not at all) | US-COMPARATIVE-ANALYSIS-R005 (a repeated review changes nothing) | US-COMPARATIVE-ANALYSIS-R005 (200 decisions a review) | US-COMPARATIVE-ANALYSIS-R005 (an agent cannot review) | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R006` | US-COMPARATIVE-ANALYSIS-R006 (an unknown predecessor stops the run) | US-COMPARATIVE-ANALYSIS-R006 (a subject that is gone is stated as not available) | US-COMPARATIVE-ANALYSIS-R006 (the engine accepts one successor for each comparison) | US-COMPARATIVE-ANALYSIS-R006 (a stopped run is resumed by its id) | US-COMPARATIVE-ANALYSIS-R006 (a repeated run with no change adds nothing) | US-COMPARATIVE-ANALYSIS-R006 (32 subjects) | US-COMPARATIVE-ANALYSIS-R006 (the predecessor must be visible to the caller) | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R007.1` | US-COMPARATIVE-ANALYSIS-R007.1 (a path that does not exist stops with a question) | US-COMPARATIVE-ANALYSIS-R007.1 (no engine stops the run) | US-COMPARATIVE-ANALYSIS-R007.1 (one part opens the comparison) | US-COMPARATIVE-ANALYSIS-R007.1 (a stopped intake is started again with the same id) | US-COMPARATIVE-ANALYSIS-R007.1 (the id is reused) | US-COMPARATIVE-ANALYSIS-R007.1 (32 other subjects) | US-COMPARATIVE-ANALYSIS-R007.1 (each part uses the identity of the caller) | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R007.2` | US-COMPARATIVE-ANALYSIS-R007.2 (a commit that does not exist gives the reason) | US-COMPARATIVE-ANALYSIS-R007.2 (a failed ingest gives the reason) | US-COMPARATIVE-ANALYSIS-R007.2 (ingests are independent) | US-COMPARATIVE-ANALYSIS-R007.2 (the other repositories go on) | US-COMPARATIVE-ANALYSIS-R007.2 (a commit is ingested once) | US-COMPARATIVE-ANALYSIS-R007.2 (30 min for one ingest) | US-COMPARATIVE-ANALYSIS-R007.2 (the access of the caller is used) | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R007.3` | US-COMPARATIVE-ANALYSIS-R007.3 (a finding for another subject is dropped) | US-COMPARATIVE-ANALYSIS-R007.3 (a page that cannot be read gives the reason) | US-COMPARATIVE-ANALYSIS-R007.3 (a stale revision is read again once) | US-COMPARATIVE-ANALYSIS-R007.3 (sent batches stay when a part stops) | US-COMPARATIVE-ANALYSIS-R007.3 (finding ids come from the content) | US-COMPARATIVE-ANALYSIS-R007.3 (200 pages for one subject) | US-COMPARATIVE-ANALYSIS-R007.3 (only public pages and the documents of the caller are read) | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R007.4` | US-COMPARATIVE-ANALYSIS-R007.4 (a licence text that is not known is sent as it stands) | US-COMPARATIVE-ANALYSIS-R007.4 (no receipt gives the reason) | n/a: one part does this step | US-COMPARATIVE-ANALYSIS-R007.4 (the part goes on with the next subject) | US-COMPARATIVE-ANALYSIS-R007.4 (finding ids come from the content) | US-COMPARATIVE-ANALYSIS-R007.4 (32 other subjects) | n/a: the facts are public or the row reads files only | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R007.5` | US-COMPARATIVE-ANALYSIS-R007.5 (an open level blocks the seal) | US-COMPARATIVE-ANALYSIS-R007.5 (no engine keeps the parts and stops) | US-COMPARATIVE-ANALYSIS-R007.5 (one step seals) | US-COMPARATIVE-ANALYSIS-R007.5 (a refused seal leaves the record open) | US-COMPARATIVE-ANALYSIS-R007.5 (a repeated seal changes nothing) | US-COMPARATIVE-ANALYSIS-R007.5 (a part over 60 min ends with a reason) | US-COMPARATIVE-ANALYSIS-R007.5 (the identity of the caller is used) | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R007.6` | US-COMPARATIVE-ANALYSIS-R007.6 (a decline without a reason is asked again) | US-COMPARATIVE-ANALYSIS-R007.6 (no engine keeps the gaps open) | US-COMPARATIVE-ANALYSIS-R007.6 (the engine lets one review win) | US-COMPARATIVE-ANALYSIS-R007.6 (the files are removed even when the review fails) | US-COMPARATIVE-ANALYSIS-R007.6 (a repeated review changes nothing) | US-COMPARATIVE-ANALYSIS-R007.6 (200 decisions) | US-COMPARATIVE-ANALYSIS-R007.6 (an agent cannot review) | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R007.7` | n/a: the input is fixed by the test or the row | US-COMPARATIVE-ANALYSIS-R007.7 (no engine fails the test with its name) | US-COMPARATIVE-ANALYSIS-R007.7 (parts end in any order) | n/a: the step is whole or fails | US-COMPARATIVE-ANALYSIS-R007.7 (a second run gives an equal report) | US-COMPARATIVE-ANALYSIS-R007.7 (60 s) | n/a: the facts are public or the row reads files only | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R008` | US-COMPARATIVE-ANALYSIS-R008 (a part with no subject is not started) | US-COMPARATIVE-ANALYSIS-R008 (a missing agent ends the part with a reason) | US-COMPARATIVE-ANALYSIS-R008 (parts write under their own finding ids) | US-COMPARATIVE-ANALYSIS-R008 (the other parts go on) | US-COMPARATIVE-ANALYSIS-R008 (one retry) | US-COMPARATIVE-ANALYSIS-R008 (the call budget of the plan) | US-COMPARATIVE-ANALYSIS-R008 (a part holds the scopes of the caller only) | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R009` | n/a: the input is fixed by the test or the row | US-COMPARATIVE-ANALYSIS-R009 (no engine gives no report) | US-COMPARATIVE-ANALYSIS-R009 (the order of batches changes nothing) | n/a: the step is whole or fails | US-COMPARATIVE-ANALYSIS-R009 (equal findings give equal bytes) | US-COMPARATIVE-ANALYSIS-R009 (2,000 capabilities) | n/a: the facts are public or the row reads files only | n/a: the skill stores no format |
| `US-COMPARATIVE-ANALYSIS-R010` | n/a: the input is fixed by the test or the row | n/a: the row reads files only | n/a: one part does this step | US-COMPARATIVE-ANALYSIS-R010 (a change that deletes the old skill without the new parts fails the test) | n/a: the row runs once | n/a: the row holds no limit of its own | n/a: the facts are public or the row reads files only | n/a: the skill stores no format |
