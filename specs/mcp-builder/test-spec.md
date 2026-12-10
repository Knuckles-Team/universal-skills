# US-MCP-BUILDER — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-MCP-BUILDER-R011.1` | `tests/test_mcp_builder_connector_scaffold.py::test_scaffold_emits_exactly_the_minimal_tree` | Exact 33-file connector-owned tree holds on a generated connector. |
| T-002 | `US-MCP-BUILDER-R011.2` | `tests/test_mcp_builder_connector_scaffold.py::test_generation_is_deterministic` | Deterministic output holds on a generated connector. |
| T-003 | `US-MCP-BUILDER-R011.3` | `tests/test_mcp_builder_connector_scaffold.py::test_identity_and_version_live_in_pyproject_only` | Identity and version in pyproject only holds on a generated connector. |
| T-004 | `US-MCP-BUILDER-R011.4` | `tests/test_mcp_builder_connector_scaffold.py::test_one_connector_workflow_is_a_byte_copy_of_the_pipelines_template` | The one workflow equals the pipelines template byte for byte. |
| T-005 | `US-MCP-BUILDER-R011.5` | `tests/test_mcp_builder_connector_scaffold.py::test_one_tool_per_operation_with_risk_annotations` | One tool per operation with risk classes holds on a generated connector. |
| T-006 | `US-MCP-BUILDER-R011.6` | `tests/test_mcp_builder_connector_scaffold.py::test_sources_load_as_typed_declaration_with_no_manifest_file` | Sources declared as data holds on a generated connector. |
| T-007 | `US-MCP-BUILDER-R011.7` | `tests/test_mcp_builder_connector_scaffold.py::test_prompt_skill_and_ontology_are_served_over_mcp` | Content served over MCP holds on a generated connector. |
| T-008 | `US-MCP-BUILDER-R011.8` | `tests/test_mcp_builder_connector_scaffold.py::test_ontology_rolls_up_to_a_core_class_and_never_imports_the_parent` | Ontology rolls up to a core class holds on a generated connector. |
| T-009 | `US-MCP-BUILDER-R011.9` | `tests/test_mcp_builder_connector_scaffold.py::test_pipelines_connector_gates_pass` | Pipelines connector gates pass holds on a generated connector. |
| T-010 | `US-MCP-BUILDER-R011.10` | `tests/test_mcp_builder_connector_scaffold.py::test_ontology_graph_check_passes_against_the_core_ontology` | Ontology graph check passes holds on a generated connector. |
| T-011 | `US-MCP-BUILDER-R011.11` | `tests/test_mcp_builder_connector_scaffold.py::test_generated_package_passes_the_sdk_conformance_plugin` | SDK conformance plugin passes holds on a generated connector. |
| T-012 | `US-MCP-BUILDER-R011.12` | `tests/test_mcp_builder_connector_scaffold.py::test_client_is_one_sdk_auth_declaration_with_no_own_transport` | Client from one SDK auth declaration holds on a generated connector. |
| T-013 | `US-MCP-BUILDER-R011.13` | `tests/test_mcp_builder_connector_scaffold.py::test_optional_dependencies_are_sdk_extras_only` | Dependencies through SDK extras holds on a generated connector. |
| T-014 | `US-MCP-BUILDER-R011.1` | `tests/test_mcp_builder_connector_scaffold.py::test_generated_docs_source_carries_no_theme_assets` | The generated docs source holds one index page and no theme assets; the pipeline supplies the theme. |
| T-015 | `US-MCP-BUILDER-R011.14` | `tests/test_mcp_builder_connector_scaffold.py::test_connector_inherits_the_organization_constitution` | The generated constitution links the organization file, names its version and holds the connector articles. |
| T-016 | `US-MCP-BUILDER-R012.1` | `tests/test_mcp_builder_connector_scaffold.py::test_wrap_project_is_deterministic` | Deterministic whole project. |
| T-017 | `US-MCP-BUILDER-R012.2` | `tests/test_mcp_builder_connector_scaffold.py::test_wrap_mounts_the_upstream_with_governance_and_no_rest_client` | Namespaced upstream with governance. |
| T-018 | `US-MCP-BUILDER-R012.3` | `tests/test_mcp_builder_connector_scaffold.py::test_wrapped_repo_passes_its_own_gates` | The generated repository passes its own gates. |
| T-019 | `US-MCP-BUILDER-R013.1` | `tests/test_mcp_builder_connector_scaffold.py::test_deploy_bundle_is_emitted_beside_the_repo` | Bundle layout. |
| T-020 | `US-MCP-BUILDER-R013.2` | `tests/test_mcp_builder_connector_scaffold.py::test_deploy_bundle_holds_no_secret_value_and_installs_the_release` | No secret value and release-only image. |
| T-021 | `US-MCP-BUILDER-R013.3` | `tests/test_mcp_builder_connector_scaffold.py::test_deploy_profile_supplies_site_values` | Site values from a deploy profile. |
| T-022 | `US-MCP-BUILDER-R011.15` | `tests/test_mcp_builder_connector_scaffold.py::test_contracts_links_and_locations_name_generated_surface` | Every contract step, link and location names a generated tool, prompt, skill or class; refusals and result fields are present. |
| T-023 | `US-MCP-BUILDER-R011.16` | `tests/test_mcp_builder_connector_scaffold.py::test_generated_connector_passes_the_pipelines_surface_gate` | The strict surface gate returns 0 with a complete record. |
| T-024 | `US-MCP-BUILDER-R011.16` | `tests/test_mcp_builder_connector_scaffold.py::test_generated_connector_passes_the_sdk_surface_self_check` | The SDK surface self-check exits 0 on the installed package. |
| T-025 | `US-MCP-BUILDER-R011.17` | `tests/test_mcp_builder_connector_scaffold.py::test_complete_restores_missing_surface_and_is_idempotent` | Missing prompts, skills and contracts are restored; a second run changes nothing. |
| T-026 | `US-MCP-BUILDER-R011.17` | `tests/test_mcp_builder_connector_scaffold.py::test_complete_never_overwrites_and_suggests_import_removal` | Existing files keep their bytes; an import of the core ontology yields a suggestion. |
| T-027 | `US-MCP-BUILDER-R011.18` | `tests/test_mcp_builder_connector_scaffold.py::test_generated_prompts_are_complete_agent_definitions` | Operator and business-role prompts hold the agent definition and match the contracts, links and roles. |
| T-028 | `US-MCP-BUILDER-R011.19` | `tests/test_connector_pack_onboarding_contract.py::test_check_sdk_rules_reports_both_defects` | The connector gate refuses engine-refused skill front matter and orphan ontology classes. |
| T-029 | `US-MCP-BUILDER-R014` | `tests/test_mcp_builder_connector_scaffold.py::test_every_proposed_operation_is_one_method_and_one_tool` | Every child row holds. |
| T-030 | `US-MCP-BUILDER-R014.1` | `tests/test_mcp_builder_connector_scaffold.py::test_payments_proposal_generates_one_tool_per_listed_operation` | The generated `Api` class holds one method per listed operation. |
| T-031 | `US-MCP-BUILDER-R014.2` | `tests/test_mcp_builder_connector_scaffold.py::test_cloud_hosting_proposal_generates_one_tool_per_listed_operation` | The generated `Api` class holds one method per listed operation. |
| T-032 | `US-MCP-BUILDER-R014.3` | `tests/test_mcp_builder_connector_scaffold.py::test_shipping_labels_proposal_generates_one_tool_per_listed_operation` | The generated `Api` class holds one method per listed operation. |
| T-033 | `US-MCP-BUILDER-R014.4` | `tests/test_mcp_builder_connector_scaffold.py::test_every_proposed_operation_is_one_method_and_one_tool` | The generated `Api` class holds one method per listed operation. |
| T-034 | `US-MCP-BUILDER-R015` | Every child row. | See each child. |
| T-035 | `US-MCP-BUILDER-R015.1` | `tests/test_mcp_builder_api_surface.py::test_extractor_lists_one_operation_per_path_and_method` | Operations come out in document order with typed arguments, resolved references and record-named path arguments. |
| T-036 | `US-MCP-BUILDER-R015.1` | `tests/test_mcp_builder_api_surface.py::test_a_recorded_list_gives_the_same_operation_shape` | A recorded list and a YAML document give the same operation shape. |
| T-037 | `US-MCP-BUILDER-R015.2` | `tests/test_mcp_builder_api_surface.py::test_risk_classes_follow_the_verb_and_each_refusal_writes_nothing` | The verb sets the risk class; each refusal code exits 2 and writes nothing. |
| T-038 | `US-MCP-BUILDER-R015.2` | `tests/test_mcp_builder_api_surface.py::test_destructive_name_tokens_match_the_sdk_classification` | The destructive name tokens equal the SDK set. |
| T-039 | `US-MCP-BUILDER-R015.3` | `tests/test_mcp_builder_api_surface.py::test_generated_api_sends_each_operation_and_is_deterministic` | Each method sends its verb, path, query and body; two runs write the same bytes. |
| T-040 | `US-MCP-BUILDER-R015.4` | `tests/test_mcp_builder_api_surface.py::test_openapi_connector_serves_one_tool_per_operation_and_passes_the_gates` | The installed connector serves one annotated tool per operation and passes the gates. |
| T-041 | `US-MCP-BUILDER-R015.5` | `tests/test_mcp_builder_api_surface.py::test_upstream_proxy_is_off_by_default_and_switches_per_connector` | The upstream is declared only while its switch and URL are set. |
| T-042 | `US-MCP-BUILDER-R016.1` | `tests/test_mcp_builder_connector_scaffold.py::test_geospatial_recipe_refuses_a_class_the_vocabulary_does_not_declare` | `--geospatial Dragon` refuses with exit 2 and no files written; an unknown class never reaches a generator. |
| T-043 | `US-MCP-BUILDER-R016.2` | `tests/test_mcp_builder_connector_scaffold.py::test_geospatial_recipe_rolls_the_stream_onto_the_named_class` | The generated sources carry `ontology_class="EarthquakeEvent"` and the generated ontology holds a `SyncRun` bookkeeping class, never the domain class. |
| T-044 | `US-MCP-BUILDER-R016.3` | `tests/test_mcp_builder_connector_scaffold.py::test_geospatial_recipe_names_the_class_across_the_surface` | The data location holds the class, both prompts serve it, and plan.md records the mapping with its binding contracts. |
| T-045 | `US-MCP-BUILDER-R016.4` | `tests/test_mcp_builder_connector_scaffold.py::test_scaffold_emits_exactly_the_minimal_tree` (existing) | The default tree is byte-identical without the recipe: the sample `{Class}Item` mapping and the 33-file tree hold. |
| T-046 | `US-MCP-BUILDER-R011.4` | `tests/test_mcp_builder_connector_scaffold.py::test_retired_workflows_are_not_emitted` | None of `pipeline.yml`, `connector-pr.yml` and `pages.yml` is generated. |
| T-047 | `US-MCP-BUILDER-R017.1` | `tests/test_mcp_builder_connector_scaffold.py::test_pyproject_carries_the_test_extra_and_the_newest_sdk_range` | The test extra and the `>=0.15.1,<0.16` range hold. |
| T-048 | `US-MCP-BUILDER-R017.1` | `tests/test_mcp_builder_connector_scaffold.py::test_pytest_ini_sets_timeout_testpaths_and_the_spec_marker` | `pytest.ini` holds the timeout, the test path and the marker. |
| T-049 | `US-MCP-BUILDER-R017.2` | `tests/test_mcp_builder_connector_scaffold.py::test_license_is_the_mit_text` | `LICENSE` is the MIT text. |
| T-050 | `US-MCP-BUILDER-R017.3` | `tests/test_mcp_builder_connector_scaffold.py::test_readme_has_the_standard_sections_in_order` | The README sections appear in the standard order. |
| T-051 | `US-MCP-BUILDER-R017.3` | `tests/test_mcp_builder_connector_scaffold.py::test_readme_tables_follow_the_generated_tree` | The Tools and Configuration tables name the generated tools and settings. |
| T-052 | `US-MCP-BUILDER-R017.4` | `tests/test_mcp_builder_connector_scaffold.py::test_research_has_six_sections_and_a_pending_reviewer` | `research.md` holds the six sections and the reviewer is `pending`. |
| T-053 | `US-MCP-BUILDER-R017.4` | `tests/test_mcp_builder_connector_scaffold.py::test_every_row_carries_the_readiness_clauses_and_a_failure_mode_line` | Every row has the clauses and a failure-mode line. |
| T-054 | `US-MCP-BUILDER-R017.4` | `tests/test_mcp_builder_connector_scaffold.py::test_generated_spec_passes_the_pipelines_spec_standard` | The pipelines spec gate reports only the pending reviewer. |
| T-055 | `US-MCP-BUILDER-R017.5` | `tests/test_mcp_builder_connector_scaffold.py::test_the_id_guard_raises_the_code_the_contract_declares` | The guard message starts with a code the contract declares. |
| T-056 | `US-MCP-BUILDER-R017.6` | `tests/test_mcp_builder_connector_scaffold.py::test_the_typed_refusal_switch_generates_refusal_error` | Setting `TYPED_REFUSAL_SDK` generates `RefusalError` and raises the floor. |
| T-057 | `US-MCP-BUILDER-R017.7` | `tests/test_mcp_builder_connector_scaffold.py::test_every_variant_carries_the_standard_files` | Each variant carries the standard files. |
| T-058 | `US-MCP-BUILDER-R018` | `tests/test_mcp_builder_pages_publication.py::test_absent_pages_created_once_then_rechecks_branch_without_dispatch` | Pages is created once, the head is rechecked and no dispatch is sent. |
| T-059 | `US-MCP-BUILDER-R018` | `tests/test_mcp_builder_pages_publication.py::test_public_publication_uses_shared_pages_helper_after_tree_readback` | The public publication configures Pages after the tree readback. |
| T-060 | `US-MCP-BUILDER-R018` | `tests/test_mcp_builder_pages_publication.py::test_publication_requires_checked_docs_assets_before_remote_calls` | A public source without the connector workflow or the docs refuses before any remote call. |
| T-061 | `US-MCP-BUILDER-R019` | `tests/test_mcp_builder_connector_scaffold.py::test_generated_docs_layout_matches_the_connector_workflow_defaults` | The tree has `docs/index.md`, no `pages/`, no content-source override, and the workflow default equals `docs`. |
