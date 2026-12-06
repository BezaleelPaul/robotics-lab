"""Unit & integration tests for ShelfGuard Rover simulator."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "simulation"))

from rover_sim import Obstacle, RoverSimulator  # noqa: E402


class TestShelfGuardRover(unittest.TestCase):
    def test_patrol_avoids_obstacle_without_collision(self):
        sim = RoverSimulator(obstacles=[Obstacle(0.55, 0.0, 0.14)])
        modes = set()
        for _ in range(300):
            st = sim.step(0.05)
            modes.add(st.mode)
        self.assertEqual(sim.state.collisions, 0)
        self.assertIn("AVOID_TURN", modes)
        self.assertIn("PATROL", modes)

    def test_raycast_detects_front_obstacle(self):
        sim = RoverSimulator(obstacles=[Obstacle(0.50, 0.0, 0.10)])
        dist = sim.measure_front_distance()
        self.assertGreater(dist, 0.20)
        self.assertLess(dist, 0.45)


if __name__ == "__main__":
    unittest.main()
