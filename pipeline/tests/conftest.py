import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))

PACK_PATH = os.path.join(ROOT, "data", "data-pack.json")
GEO_DEPLOYED = os.path.join(ROOT, "assets", "geo", "countries.pack.geojson")


@pytest.fixture(scope="session")
def pack():
    with open(PACK_PATH, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="session")
def geo_deployed():
    with open(GEO_DEPLOYED, encoding="utf-8") as f:
        return json.load(f)
