# VisualSweep QA test report

Generated: 2026-12-11T11:15:46+08:00

All fixtures are generated locally with Pillow. No photographs are downloaded.

## Summary

| Outcome | Count |
| --- | ---: |
| passed | 232 |
| failed | 0 |
| skipped | 3 |
| xfailed | 0 |
| xpassed | 0 |
| error | 0 |

Total collected: 237

## Scenario coverage

| Scenario | Test | Outcome |
| --- | --- | --- |
| cross-cutting | test_agents_documents_architecture_and_rules | passed |
| cross-cutting | test_configure_produces_sidecar_settings | passed |
| cross-cutting | test_cli_argv_targets_entry_point_and_modules | passed |
| cross-cutting | test_build_argv_forwards_dist_work_and_spec_paths | passed |
| cross-cutting | test_connection_settings | passed |
| cross-cutting | test_corruption_is_reported | passed |
| cross-cutting | test_corruption_can_be_reset | passed |
| cross-cutting | test_one_connection_serves_all_threads | passed |
| cross-cutting | test_transaction_rolls_back_on_error | passed |
| cross-cutting | test_execute_many_counts_rows | passed |
| cross-cutting | test_public_api_is_exported | passed |
| cross-cutting | test_record_and_list_quarantine | passed |
| cross-cutting | test_mark_restored_hides_entry_by_default | passed |
| cross-cutting | test_mark_missing_entry_returns_false | passed |
| cross-cutting | test_add_and_get_image | passed |
| cross-cutting | test_add_images_writes_batch | passed |
| cross-cutting | test_add_images_accepts_empty_batch | passed |
| cross-cutting | test_missing_image_returns_none | passed |
| cross-cutting | test_add_image_replaces_existing_path | passed |
| cross-cutting | test_path_values_are_bound_parameters | passed |
| cross-cutting | test_update_image_changes_selected_columns | passed |
| cross-cutting | test_update_image_rejects_unknown_column | passed |
| cross-cutting | test_remove_image | passed |
| cross-cutting | test_cache_lookup_requires_matching_metadata | passed |
| cross-cutting | test_start_and_finish_scan | passed |
| cross-cutting | test_finish_missing_scan_returns_false | passed |
| cross-cutting | test_list_scans_respects_limit | passed |
| cross-cutting | test_fresh_database_reaches_current_version | passed |
| cross-cutting | test_images_table_and_indexes_exist | passed |
| cross-cutting | test_newer_schema_is_rejected | passed |
| cross-cutting | test_scan_and_quarantine_tables_exist | passed |
| cross-cutting | test_schema_version_tracks_migration_count | passed |
| cross-cutting | test_retrieves_pairs_within_review_radius | passed |
| cross-cutting | test_each_pair_is_yielded_once | passed |
| cross-cutting | test_excluded_distance_produces_no_pair | passed |
| cross-cutting | test_center_region_hash_matches_a_saved_crop | passed |
| cross-cutting | test_region_hashes_are_stable | passed |
| cross-cutting | test_variant_hashes_fall_back_for_unreadable_path | passed |
| cross-cutting | test_crop_candidate_detected_when_enabled | passed |
| cross-cutting | test_crop_mode_disabled_by_default | passed |
| cross-cutting | test_unrelated_image_is_not_a_crop_candidate | passed |
| cross-cutting | test_detection_documents_algorithm_and_limits | passed |
| cross-cutting | test_groups_identical_digests | passed |
| cross-cutting | test_no_group_for_unique_files | passed |
| cross-cutting | test_grouping_is_order_independent | passed |
| cross-cutting | test_empty_index_returns_no_candidates | passed |
| cross-cutting | test_exact_lookup | passed |
| cross-cutting | test_radius_query_is_complete | passed |
| cross-cutting | test_64_bit_values_are_supported | passed |
| cross-cutting | test_negative_radius_is_rejected | passed |
| cross-cutting | test_hamming_distance_counts_bits | passed |
| cross-cutting | test_hash_conversion_roundtrip | passed |
| cross-cutting | test_band_boundaries | passed |
| cross-cutting | test_review_can_be_excluded | passed |
| cross-cutting | test_invalid_configuration_is_rejected | passed |
| cross-cutting | test_public_api_is_exported | passed |
| cross-cutting | test_member_carries_record_metadata | passed |
| cross-cutting | test_ranking_prefers_resolution_then_size | passed |
| cross-cutting | test_group_id_and_keeper_are_deterministic | passed |
| cross-cutting | test_single_member_is_not_a_group | passed |
| cross-cutting | test_groups_never_share_a_path | passed |
| cross-cutting | test_detection_does_not_remove_files | passed |
| cross-cutting | test_consistency_check_rejects_transitive_chaining | passed |
| cross-cutting | test_representative_mode_allows_a_wider_group | passed |
| cross-cutting | test_skip_set_excludes_paths | passed |
| cross-cutting | test_real_transformed_images_group_together | passed |
| cross-cutting | test_readme_covers_setup_and_development | passed |
| cross-cutting | test_required_icons_exist | passed |
| cross-cutting | test_png_icons_have_expected_dimensions | passed |
| cross-cutting | test_generated_directories_are_ignored | passed |
| cross-cutting | test_engine_packages_exist | passed |
| cross-cutting | test_lockfile_pins_tauri_dependencies | passed |
| cross-cutting | test_state_transitions_and_byte_accumulation | passed |
| cross-cutting | test_operation_state_and_rows | passed |
| cross-cutting | test_list_operations_reports_recent_history | passed |
| cross-cutting | test_begin_operation_records_pending_files | passed |
| cross-cutting | test_held_files_lists_only_moved_rows | passed |
| cross-cutting | test_corrupt_image_cannot_be_signed | passed |
| cross-cutting | test_unsupported_file_keeps_its_payload | passed |
| 07-corrupted-image-files | test_corrupt_image_is_counted_as_failure_and_not_cached | passed |
| 07-corrupted-image-files | test_process_image_reports_failure_for_truncated_png | passed |
| 08-unsupported-image-files | test_discovery_skips_unsupported_extensions_and_accepts_uppercase | passed |
| 08-unsupported-image-files | test_scan_ignores_unsupported_files | passed |
| 09-empty-directories | test_empty_directory_scan_produces_zero_work_and_one_history_row | passed |
| 09-empty-directories | test_missing_directory_and_non_recursive_mode_yield_nothing | passed |
| 13-cache-invalidation | test_valid_cache_is_reused_without_reprocessing | passed |
| 13-cache-invalidation | test_mtime_change_invalidates_cache | passed |
| 13-cache-invalidation | test_size_mismatch_and_hash_version_change_invalidate_cache | passed |
| 15-cancellation-during-scanning | test_cancellation_triggered_mid_scan_stops_after_current_batch | passed |
| 15-cancellation-during-scanning | test_cancellation_before_first_batch_writes_no_records | passed |
| 16-concurrent-processing | test_parallel_scan_processes_every_image_exactly_once | passed |
| 16-concurrent-processing | test_shared_database_handles_parallel_single_file_writes | passed |
| 17-database-recovery-and-transactions | test_corruption_blocks_open_unless_reset_is_requested | passed |
| 17-database-recovery-and-transactions | test_failed_transaction_leaves_no_partial_write | passed |
| 17-database-recovery-and-transactions | test_bulk_write_rolls_back_all_rows_on_constraint_failure | passed |
| 17-database-recovery-and-transactions | test_migration_is_idempotent_across_reopen | passed |
| 14-duplicate-grouping-accuracy | test_precision_and_recall_on_labeled_dataset | passed |
| 14-duplicate-grouping-accuracy | test_group_members_never_appear_in_two_groups | passed |
| 01-identical-different-filenames | test_identical_bytes_with_different_filenames_form_exact_group | passed |
| 02-identical-different-resolution | test_same_photo_at_two_resolutions_forms_visual_group | passed |
| 03-different-jpeg-compression | test_different_jpeg_quality_forms_visual_group | passed |
| 04-slight-brightness-change | test_slight_brightness_change_forms_strong_visual_group | passed |
| 05-slightly-cropped-images | test_five_percent_crop_is_detected_by_default_config | passed |
| 05-slightly-cropped-images | test_twenty_percent_center_crop_needs_crop_mode | passed |
| 05-slightly-cropped-images | test_mid_range_crop_is_a_known_detection_gap | passed |
| 06-completely-unrelated-photographs | test_unrelated_scenes_are_never_grouped | passed |
| cross-cutting | test_scene_generation_is_deterministic | passed |
| cross-cutting | test_centered_crop_keeps_an_approximately_requested_share | passed |
| cross-cutting | test_labeled_fixture_exposes_expected_sources_and_pairs | passed |
| cross-cutting | test_records_use_real_hashes_from_production_helpers | passed |
| 14-duplicate-grouping-accuracy | test_detection_memory_peak_is_bounded | passed |
| 07-corrupted-image-files | test_image_signature_memory_peak_is_bounded | passed |
| cross-cutting | test_predicted_pairs_expands_group_membership | passed |
| cross-cutting | test_pair_scores_counts_true_false_and_missing_pairs | passed |
| cross-cutting | test_pair_scores_reports_zero_precision_for_empty_predictions | passed |
| 11-files-modified-after-first-scan | test_modified_file_is_reprocessed_and_record_updated | passed |
| 12-files-renamed-after-scanning | test_renamed_file_is_processed_at_new_path_and_old_record_is_stale | passed |
| cross-cutting | test_measurement_log_keeps_values_and_details | passed |
| cross-cutting | test_format_value_uses_precision_and_thousands_separators | passed |
| cross-cutting | test_record_keeps_last_meaningful_outcome | not-run |
| 10-permission-errors | test_discovery_survives_unreadable_directory | passed |
| 10-permission-errors | test_discovery_skips_file_that_cannot_be_stated | passed |
| 10-permission-errors | test_process_image_returns_failed_result_on_permission_error | passed |
| cross-cutting | test_write_report_includes_all_sections | not-run |
| 16-concurrent-processing | test_scan_throughput_is_measured | passed |
| 14-duplicate-grouping-accuracy | test_detection_throughput_is_measured | passed |
| cross-cutting | test_batch_moves_every_file_and_reports_bytes | passed |
| cross-cutting | test_batch_keeps_the_original_when_a_file_fails | passed |
| cross-cutting | test_interrupted_operation_is_resumable | passed |
| cross-cutting | test_batch_uses_the_pictures_quarantine_root | passed |
| cross-cutting | test_recovery_documents_guarantees_and_procedures | passed |
| cross-cutting | test_default_root_is_the_pictures_subfolder | passed |
| cross-cutting | test_env_override_pins_the_location | passed |
| cross-cutting | test_pictures_folder_created_when_missing | passed |
| cross-cutting | test_sha256_file_reports_known_digest | passed |
| cross-cutting | test_unique_destination_never_overwrites | passed |
| cross-cutting | test_copy_verified_moves_bytes_and_rejects_a_corrupt_copy | passed |
| cross-cutting | test_transfer_one_releases_source_and_marks_moved | passed |
| cross-cutting | test_release_source_refuses_when_digest_mismatch | passed |
| cross-cutting | test_transfer_one_refuses_to_overwrite_existing_destination | passed |
| cross-cutting | test_transfer_one_resumes_an_interrupted_cross_volume_copy | passed |
| cross-cutting | test_plan_move_reserves_a_same_batch_collision | passed |
| cross-cutting | test_plan_move_reserves_colliding_names_and_rejects_missing | passed |
| cross-cutting | test_public_api_is_exported | passed |
| cross-cutting | test_restore_returns_files_to_their_original_paths | passed |
| cross-cutting | test_restore_refuses_to_overwrite_and_rejects_a_corrupt_copy | passed |
| cross-cutting | test_restore_file_restores_one_row_and_reports_the_result | passed |
| cross-cutting | test_manifest_declares_required_packages | passed |
| cross-cutting | test_records_outside_the_last_scan_root_are_excluded | passed |
| cross-cutting | test_nested_files_follow_the_subfolder_setting | passed |
| cross-cutting | test_a_scan_root_never_leaks_into_a_siblings_prefix | passed |
| cross-cutting | test_no_scan_yet_keeps_the_full_library_visible | passed |
| cross-cutting | test_duplicate_results_are_idempotent_for_repeat_calls | passed |
| cross-cutting | test_case_differing_root_hides_records_as_a_known_gap | passed |
| cross-cutting | test_discovers_supported_extensions | passed |
| cross-cutting | test_subdirectory_toggle | passed |
| cross-cutting | test_empty_and_non_image_files_are_skipped | passed |
| cross-cutting | test_missing_root_yields_nothing | passed |
| cross-cutting | test_folder_named_like_an_image_is_not_yielded | passed |
| cross-cutting | test_deep_nesting_respects_the_subfolder_flag | passed |
| cross-cutting | test_extension_embedded_mid_name_is_not_treated_as_an_image | passed |
| cross-cutting | test_batched_splits_and_flushes | passed |
| cross-cutting | test_scan_processes_images_and_records_history | passed |
| cross-cutting | test_scan_uses_cache_on_second_run | passed |
| cross-cutting | test_worker_limits_are_validated | passed |
| cross-cutting | test_progress_reports_each_file | passed |
| cross-cutting | test_cancellation_stops_before_processing | passed |
| cross-cutting | test_sha256_matches_hashlib | passed |
| cross-cutting | test_signature_returns_64_bit_hash_and_metadata | passed |
| cross-cutting | test_exif_orientation_is_applied | passed |
| cross-cutting | test_corrupt_image_raises | passed |
| cross-cutting | test_formatter_emits_json_with_extra_fields | passed |
| cross-cutting | test_configure_logging_is_idempotent | passed |
| cross-cutting | test_file_result_carries_record_and_outcome | passed |
| cross-cutting | test_progress_carries_counters | passed |
| cross-cutting | test_outcome_reports_cancellation | passed |
| cross-cutting | test_public_api_is_exported | passed |
| cross-cutting | test_process_and_cache_reuse | passed |
| cross-cutting | test_changed_file_and_hash_version_reprocess | passed |
| cross-cutting | test_corrupt_and_missing_files_fail | passed |
| cross-cutting | test_needs_rescan_tracks_cache_state | passed |
| cross-cutting | test_warm_hashing_loads_heavy_modules | passed |
| cross-cutting | test_warm_hashing_runs_a_real_phash_and_is_idempotent | passed |
| security-symlink-guards | test_discovery_does_not_follow_directory_junctions | skipped |
| security-symlink-guards | test_process_image_refuses_a_symlink | skipped |
| security-symlink-guards | test_thumbnail_generation_refuses_a_symlink | skipped |
| security-symlink-guards | test_run_lines_survives_a_malformed_line | passed |
| cross-cutting | test_entry_point_dispatches_start_and_status | passed |
| cross-cutting | test_entry_point_status_reports_no_active_scan | passed |
| cross-cutting | test_entry_point_ignores_blank_lines | passed |
| cross-cutting | test_response_must_carry_one_payload | passed |
| cross-cutting | test_decode_request_reads_fields_and_defaults_params | passed |
| cross-cutting | test_encode_response_round_trips_success_and_failure | passed |
| cross-cutting | test_encode_response_is_a_single_line | passed |
| cross-cutting | test_quarantine_handler_moves_files_and_reports | passed |
| cross-cutting | test_quarantine_handler_reports_a_rejected_batch | passed |
| cross-cutting | test_quarantine_list_reports_held_files_and_root | passed |
| cross-cutting | test_restore_single_file_by_seq | passed |
| cross-cutting | test_restore_handler_returns_files_and_history_reports | passed |
| cross-cutting | test_begin_scan_reports_started_then_completed | passed |
| cross-cutting | test_cancel_marks_scan_cancelled | passed |
| cross-cutting | test_scan_state_is_none_when_idle | passed |
| cross-cutting | test_progress_reports_counters_and_current_file | passed |
| cross-cutting | test_duplicates_returns_groups | passed |
| cross-cutting | test_duplicates_scope_out_subfolders_when_scan_excludes_them | passed |
| cross-cutting | test_stats_reports_indexed_images_and_scans | passed |
| cross-cutting | test_dispatch_routes_start_and_status | passed |
| cross-cutting | test_dispatch_reports_unknown_command | passed |
| cross-cutting | test_dispatch_rejects_invalid_root | passed |
| cross-cutting | test_worker_count_falls_back_to_the_default_for_bad_values | passed |
| cross-cutting | test_batch_size_scales_with_the_worker_count | passed |
| cross-cutting | test_start_forwards_the_requested_worker_count | passed |
| cross-cutting | test_errors_handler_returns_recorded_failures | passed |
| cross-cutting | test_thumbnails_command_generates_into_a_managed_dir | passed |
| cross-cutting | test_thumbnails_command_accepts_dict_entries_and_drops_invalid_ones | passed |
| cross-cutting | test_support_directories_exist | passed |
| cross-cutting | test_placeholder_modules_exist | passed |
| cross-cutting | test_scratch_fixtures_are_ignored_by_git | passed |
| cross-cutting | test_index_html_shows_a_boot_splash_before_react | passed |
| cross-cutting | test_window_background_matches_the_splash | passed |
| cross-cutting | test_tauri_config_declares_dev_and_build | passed |
| cross-cutting | test_default_capability_is_scoped_to_main_window | passed |
| cross-cutting | test_frontend_capability_exposes_no_shell_or_filesystem | passed |
| cross-cutting | test_bundle_embeds_the_python_sidecar | passed |
| cross-cutting | test_tauri_crate_files_exist | passed |
| cross-cutting | test_cargo_manifest_uses_tauri_v2 | passed |
| cross-cutting | test_cargo_manifest_declares_the_shell_plugin | passed |
| cross-cutting | test_cargo_manifest_declares_the_dialog_plugin | passed |
| cross-cutting | test_windows_test_harness_declares_common_controls | passed |
| cross-cutting | test_generates_jpeg_from_all_supported_formats | passed |
| cross-cutting | test_wide_image_keeps_its_aspect_ratio | passed |
| cross-cutting | test_exif_orientation_is_corrected_before_sizing | passed |
| cross-cutting | test_unchanged_source_is_not_regenerated | passed |
| cross-cutting | test_missing_source_reports_missing_without_crashing | passed |
| cross-cutting | test_corrupt_source_reports_corrupt_without_crashing | passed |
| cross-cutting | test_keys_are_content_addressed | passed |
| cross-cutting | test_many_items_generate_in_parallel | passed |

## Measurements

Memory figures are Python level tracemalloc peaks; native Pillow buffers are not counted.

| Name | Value | Unit | Details |
| --- | ---: | --- | --- |
| transaction_rollback_rows_persisted | 0.0000 | rows | aborted transaction |
| detection_precision | 1.0000 | ratio | tp=7 fp=0 |
| detection_recall | 1.0000 | ratio | tp=7 fn=0 |
| detection_f1 | 1.0000 | ratio | labeled fixture |
| detection_peak_memory | 1.9497 | MiB | 5000 records, tracemalloc peak |
| image_signature_peak_memory | 0.0644 | MiB | 1500x1500 RGB image, tracemalloc peak |
| scan_throughput | 1,181.9 | images/s | 48 generated images, 4 workers |
| detection_throughput | 3,855.0 | records/s | 2000 synthetic records |

## Known gaps

| Test | Reason |
| --- | --- |
| test_mid_range_crop_is_a_known_detection_gap | A 10 percent centered crop is missed by default and crop modes |
| test_renamed_file_is_processed_at_new_path_and_old_record_is_stale | Renaming leaves the old path cached because there is no cache garbage collection |
| test_case_differing_root_hides_records_as_a_known_gap | _scope_records prefixes are case sensitive, so on a case insensitive filesystem a root whose case differs from the cached paths hides them; the comparison should follow the filesystem case rules |

## Failed tests

- none
