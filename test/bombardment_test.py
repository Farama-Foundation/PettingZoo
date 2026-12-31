from pettingzoo.classic import rps_v2, tictactoe_v4
from pettingzoo.test.bombardment_test import bombardment_test


def test_bombardment_rps():
    bombardment_test(rps_v2.env(), cycles=2)


def test_bombardment_tictactoe():
    bombardment_test(tictactoe_v4.env(), cycles=2)
