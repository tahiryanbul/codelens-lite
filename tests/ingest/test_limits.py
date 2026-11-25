from codelens.ingest import limits


def test_limit_values_match_acceptance_criteria():
    assert limits.MAX_PY_BYTES == 1_048_576
    assert limits.MAX_ZIP_BYTES == 20_971_520
    assert limits.MAX_PY_FILES == 100
    assert limits.MAX_ZIP_ENTRIES == 1000
    assert limits.MAX_TOTAL_UNCOMPRESSED == 104_857_600


def test_total_limit_equals_file_count_times_file_size():
    assert limits.MAX_TOTAL_UNCOMPRESSED == limits.MAX_PY_FILES * limits.MAX_PY_BYTES
