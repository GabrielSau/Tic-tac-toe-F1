import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from database import Base, Driver, Team, Win, check_driver_compatibility

# --- Setup base de données en mémoire ---

@pytest.fixture(scope="module")
def engine():
    e = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(e)
    return e

@pytest.fixture(scope="module")
def session(engine):
    Session = sessionmaker(bind=engine)
    s = Session()

    # Équipes
    ferrari = Team(id="ferrari", name="Ferrari")
    mclaren = Team(id="mclaren", name="McLaren")
    s.add_all([ferrari, mclaren])

    # Pilotes
    hamilton = Driver(
        id="hamilton", name="Lewis Hamilton", country="British",
        is_world_champion=True, has_won_race=True,
        first_year=2007, last_year=2024
    )
    hamilton.teams.append(ferrari)
    hamilton.teams.append(mclaren)

    leclerc = Driver(
        id="leclerc", name="Charles Leclerc", country="Monégasque",
        is_world_champion=False, has_won_race=True,
        first_year=2018, last_year=2024
    )
    leclerc.teams.append(ferrari)

    rookie = Driver(
        id="rookie", name="John Rookie", country="French",
        is_world_champion=False, has_won_race=False,
        first_year=2023, last_year=2024
    )

    s.add_all([hamilton, leclerc, rookie])

    # Victoires
    s.add(Win(driver_id="hamilton", circuit_name="Monaco", year=2019, track_url=None))
    s.add(Win(driver_id="leclerc", circuit_name="Monza", year=2019, track_url=None))

    s.commit()

    # Patch SessionLocal pour pointer vers cette session de test
    import database
    database.SessionLocal = sessionmaker(bind=engine)

    yield s
    s.close()


# --- Tests check_driver_compatibility ---

class TestCheckDriverCompatibility:

    def test_team_match(self, session):
        assert check_driver_compatibility("hamilton", "team", "ferrari") is True

    def test_team_no_match(self, session):
        assert check_driver_compatibility("leclerc", "team", "mclaren") is False

    def test_team_by_name(self, session):
        assert check_driver_compatibility("hamilton", "team", "McLaren") is True

    def test_country_match(self, session):
        assert check_driver_compatibility("hamilton", "country", "British") is True

    def test_country_no_match(self, session):
        assert check_driver_compatibility("hamilton", "country", "French") is False

    def test_win_match(self, session):
        assert check_driver_compatibility("hamilton", "win", "Monaco") is True

    def test_win_no_match(self, session):
        assert check_driver_compatibility("leclerc", "win", "Monaco") is False

    def test_champion_true(self, session):
        assert check_driver_compatibility("hamilton", "champion", None) is True

    def test_champion_false(self, session):
        assert check_driver_compatibility("leclerc", "champion", None) is False

    def test_decade_overlap(self, session):
        # Hamilton actif 2007-2024, la décennie 2010-2019 chevauche
        assert check_driver_compatibility("hamilton", "decade", (2010, 2019)) is True

    def test_decade_no_overlap(self, session):
        # Rookie actif 2023-2024, la décennie 1990-1999 ne chevauche pas
        assert check_driver_compatibility("rookie", "decade", (1990, 1999)) is False

    def test_unknown_driver_returns_false(self, session):
        assert check_driver_compatibility("ghost_driver", "champion", None) is False
