import pytest

from predict import MODEL_FILE, drivers, estimate, load_bundle, make_house, price_range

pytestmark = pytest.mark.skipif(not MODEL_FILE.exists(), reason="run python src/train.py first")


@pytest.fixture(scope="module")
def bundle():
    return load_bundle()


@pytest.fixture(scope="module")
def jonzac_code(bundle):
    communes = bundle["communes"]
    return communes.index[communes["nom_commune"] == "Jonzac"][0]


def house(bundle, code, living_area=100):
    return make_house(bundle, code, living_area=living_area, rooms=4, garden_m2=1000, agricultural_m2=0, outbuildings=0)


def test_estimate_is_a_plausible_price(bundle, jonzac_code):
    assert 30_000 < estimate(bundle, house(bundle, jonzac_code)) < 1_000_000


def test_bigger_house_is_more_expensive(bundle, jonzac_code):
    assert estimate(bundle, house(bundle, jonzac_code, 150)) > estimate(bundle, house(bundle, jonzac_code, 80))


def test_range_is_ordered_and_condition_moves_it(bundle, jonzac_code):
    price = estimate(bundle, house(bundle, jonzac_code))
    low, likely, high = price_range(bundle, price)
    assert low < likely < high
    assert price_range(bundle, price, "To renovate")[1] < price_range(bundle, price, "Renovated")[1]


def test_drivers_cover_every_characteristic(bundle, jonzac_code):
    assert len(drivers(bundle, house(bundle, jonzac_code))) == 5
