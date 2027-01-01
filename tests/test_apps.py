from selfdrive.apps.depth_stop import decide
from selfdrive.protocol import Command


def test_nearest_object_decides():
    assert decide([1.0, 4.5], threshold=4) == Command.STOP
    assert decide([1.0, 4.0], threshold=4) == Command.FORWARD
