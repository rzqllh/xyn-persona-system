"""Integration test suite for Wave 4: Four-Character Vertical Slice."""
from core.simulation.slice import FourCharacterSlice


def test_four_character_vertical_slice_execution():
    """Verify end-to-end execution of the four-character slice."""
    slice_runner = FourCharacterSlice()

    try:
        summary = slice_runner.run_slice()

        assert summary["status"] == "PASS"
        assert summary["characters_count"] == 4
        assert summary["events_committed"] >= 5
        assert summary["privacy_outbound_audits"] >= 2

        inv = summary["invariants_verified"]
        assert inv["mem_01_privacy_boundary"] is True
        assert inv["mem_01_shared_readable"] is True
        assert inv["mem_02_factual_log_unaltered"] is True
        assert inv["soc_03_asymmetric_relations"] is True
        assert inv["privacy_b_zero_leaks"] is True
        assert inv["world_presence_consistent"] is True

    finally:
        slice_runner.close()
