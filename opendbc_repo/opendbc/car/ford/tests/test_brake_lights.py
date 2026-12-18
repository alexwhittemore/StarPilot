import pytest

from opendbc.car import Bus, structs
from opendbc.car.ford.carstate import CarState
from opendbc.car.ford.values import CAR


@pytest.mark.parametrize("identity", list(CAR))
@pytest.mark.parametrize("transmission", ["automatic", "manual"])
def test_bcm_stop_lamp_status(identity, transmission):
  cp = structs.CarParams(brand="ford", carFingerprint=str(identity), flags=int(identity.config.flags),
                         transmissionType=transmission, safetyConfigs=[{}])
  state = CarState(cp)
  parsers = state.get_can_parsers(cp)
  pt = parsers[Bus.pt]
  assert pt.message_states[0x3C3].ignore_alive == (transmission != "manual")

  def sample(ms, address, second_byte, bus=0):
    pt.update([(1_000_000_000 + ms * 1_000_000, [(address, bytes([0, second_byte]) + bytes(6), bus)])])
    state.update(parsers)
    return state.brake_lights

  assert sample(0, 0x3C3, 1, bus=2) is None
  pt.update([(1_050_000_000, [(0x3C3, bytes([0, 1]), 0)])])
  state.update(parsers)
  assert state.brake_lights is None
  assert sample(100, 0x3C3, 0xfe) is False
  assert sample(200, 0x3C3, 1) is True
  assert sample(300, 0x76, 0) is True  # A separate brake request cannot clear the lamp.
  assert sample(501, 0x76, 0) is None
  assert sample(600, 0x3C3, 0) is False
