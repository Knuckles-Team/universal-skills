# US-EXPLAINER-VIDEO quickstart

Run the proof for `US-EXPLAINER-VIDEO-R010` from the repository root with the project environment.

1. `uv run pytest tests/test_explainer_video.py::test_cli_pipeline_writes_beats_offline` enters the narration CLI hot path with a fixture narration file and proves the offline beat table.
2. `uv run pytest tests/test_explainer_video.py tests/test_explainer_film.py` runs the whole bound contract.
