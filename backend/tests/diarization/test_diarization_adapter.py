from apps.integrations.diarization import DiarizationAdapter


def test_diarization_pause_turn_segmentation():
    adapter = DiarizationAdapter()
    segments = [
        {"start": 0.0, "end": 2.0, "text": "Hi"},
        {"start": 2.1, "end": 4.0, "text": "Continuing"},
        {"start": 6.5, "end": 8.0, "text": "New speaker after pause"},
    ]
    out = adapter.diarize(None, segments)
    assert out[0]["speaker_label"] == "Speaker 1"
    assert out[1]["speaker_label"] == "Speaker 1"
    assert out[2]["speaker_label"] == "Speaker 2"
