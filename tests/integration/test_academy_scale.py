"""Integration test suite for Wave 7: 21-Persona Academy Expansion & Scale Benchmark."""
from core.simulation.academy_scale import AcademyFullSimulation


def test_wave_7_twenty_one_persona_scale_and_performance():
    """Verify full 21-persona scale, dorm capacity, and tick latency benchmark."""
    sim = AcademyFullSimulation()

    try:
        report = sim.run_benchmark_cycle(ticks=5)

        assert report["total_personas"] == 21
        assert report["ticks_executed"] == 5
        assert report["total_events"] >= 25
        assert report["latency_under_50ms"] is True
        assert report["memory_under_20mb"] is True

        # Verify presences of all 21 personas exist
        for dorm_id, personas in sim.DORM_DISTRIBUTION.items():
            for p in personas:
                pres = sim.world.get_presence(p)
                assert pres is not None
                assert pres["status"] == "PRESENT"

    finally:
        sim.close()
