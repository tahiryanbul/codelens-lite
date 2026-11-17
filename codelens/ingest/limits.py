"""Yükleme sınırları. Tüm kontroller ve testler bu sabitleri kullanır."""

MB = 1024 * 1024

MAX_PY_BYTES = 1 * MB
MAX_ZIP_BYTES = 20 * MB
MAX_PY_FILES = 100
MAX_ZIP_ENTRIES = 1000
MAX_TOTAL_UNCOMPRESSED = 100 * MB

PY_EXTENSION = ".py"
ZIP_EXTENSION = ".zip"
