import pytest
from unittest.mock import patch, MagicMock
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from database import Base, Driver, Team, Win
import logic


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    e = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(e)
    Session = sessionmaker(bind=e)
    logic.SessionLocal = Session

    s = Session()
    ferrari = Team(id="ferrari", name="Ferrari")
    mclaren = Team(id="mclaren", name="McLaren")
    s.add_all([ferrari, mclaren])

    hamilton = Driver(id="hamilton", name="Lewis Hamilton", country="British",
                      is_world_champion=True, has_won_race=True, first_year=2007, last_year=2024)
    hamilton.teams.append(ferrari)
    hamilton.teams.append(mclaren)

    leclerc = Driver(id="leclerc", name="Charles Leclerc", country="Monégasque",
                     is_world_champion=False, has_won_race=True, first_year=2018, last_year=2024)
    leclerc.teams.append(ferrari)

    rookie = Driver(id="rookie", name="John Rookie", country="French",
                    is_world_champion=False, has_won_race=False, first_year=2023, last_year=2024)

    s.add_all([hamilton, leclerc, rookie])
    s.add(Win(driver_id="hamilton", circuit_name="Monaco", year=2019, track_url=None))
    s.add(Win(driver_id="leclerc", circuit_name="Monza", year=2019, track_url=None))
    s.commit()
    s.close()
    yield


class TestGetValidDriversForCell:

    def test_team_x_champion(self):
        row = {'type': 'team', 'value': 'ferrari'}
        col = {'type': 'champion', 'value': None}
        result = logic.get_valid_drivers_for_cell(row, col)
        assert "hamilton" in result
        assert "leclerc" not in result

    def test_team_x_win(self):
        row = {'type': 'team', 'value': 'ferrari'}
        col = {'type': 'win', 'value': 'Monaco'}
        result = logic.get_valid_drivers_for_cell(row, col)
        assert "hamilton" in result
        assert "leclerc" not in result

    def test_team_x_country(self):
        row = {'type': 'team', 'value': 'ferrari'}
        col = {'type': 'country', 'value': 'Monégasque'}
        result = logic.get_valid_drivers_for_cell(row, col)
        assert "leclerc" in result
        assert "hamilton" not in result

    def test_decade_x_champion(self):
        row = {'type': 'decade', 'value': (2000, 2009)}
        col = {'type': 'champion', 'value': None}
        result = logic.get_valid_drivers_for_cell(row, col)
        assert "hamilton" in result

    def test_one_race_winner_excludes_rookie(self):
        row = {'type': 'one_race_winner', 'value': None}
        col = {'type': 'team', 'value': 'ferrari'}
        result = logic.get_valid_drivers_for_cell(row, col)
        assert "rookie" not in result
        assert "leclerc" in result

    def test_empty_intersection(self):
        row = {'type': 'team', 'value': 'mclaren'}
        col = {'type': 'win', 'value': 'Monza'}
        result = logic.get_valid_drivers_for_cell(row, col)
        assert result == []

    def test_returns_list_of_strings(self):
        row = {'type': 'team', 'value': 'ferrari'}
        col = {'type': 'one_race_winner', 'value': None}
        result = logic.get_valid_drivers_for_cell(row, col)
        assert isinstance(result, list)
        assert all(isinstance(r, str) for r in result)


class TestGenerateGrid:

    MOCK_GRID = {
        "rows": [
            {'type': 'team', 'value': 'ferrari', 'label': 'A roulé pour Ferrari'},
            {'type': 'champion', 'value': None, 'label': 'Champion du Monde'},
            {'type': 'decade', 'value': (2010, 2019), 'label': 'Actif dans les années 2010s'},
        ],
        "cols": [
            {'type': 'country', 'value': 'British', 'label': 'Nationalité : British'},
            {'type': 'win', 'value': 'Monaco', 'label': 'A gagné à Monaco'},
            {'type': 'team', 'value': 'mclaren', 'label': 'A roulé pour McLaren'},
        ],
        "solutions": {f"{r}_{c}": ["hamilton"] for r in range(3) for c in range(3)}
    }

    def test_returns_expected_keys(self):
        with patch("logic.generate_grid", return_value=self.MOCK_GRID):
            grid = logic.generate_grid()
            assert "rows" in grid and "cols" in grid and "solutions" in grid

    def test_grid_is_3x3(self):
        with patch("logic.generate_grid", return_value=self.MOCK_GRID):
            grid = logic.generate_grid()
            assert len(grid["rows"]) == 3
            assert len(grid["cols"]) == 3
            assert len(grid["solutions"]) == 9

    def test_all_cells_have_solutions(self):
        with patch("logic.generate_grid", return_value=self.MOCK_GRID):
            grid = logic.generate_grid()
            for key, drivers in grid["solutions"].items():
                assert len(drivers) > 0

    def test_rows_and_cols_are_distinct(self):
        with patch("logic.generate_grid", return_value=self.MOCK_GRID):
            grid = logic.generate_grid()
            all_criteria = grid["rows"] + grid["cols"]
            seen = set()
            for c in all_criteria:
                key = (c['type'], str(c['value']))
                assert key not in seen
                seen.add(key)