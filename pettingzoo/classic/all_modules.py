from importlib.util import find_spec

from pettingzoo.classic import (
    chess_v7,
    connect_four_v4,
    go_v7,
    hanabi_v5,
    leduc_holdem_v5,
    rps_v2,
    texas_holdem_no_limit_v7,
    texas_holdem_v5,
    tictactoe_v4,
)

classic_environments = {
    "classic/chess_v7": chess_v7,
    "classic/rps_v2": rps_v2,
    "classic/connect_four_v4": connect_four_v4,
    "classic/tictactoe_v4": tictactoe_v4,
    "classic/leduc_holdem_v5": leduc_holdem_v5,
    "classic/texas_holdem_v5": texas_holdem_v5,
    "classic/texas_holdem_no_limit_v7": texas_holdem_no_limit_v7,
    "classic/go_v7": go_v7,
}

if find_spec("pyspiel") is not None:  # Hanabi needs open_spiel (Python >= 3.11)
    classic_environments["classic/hanabi_v5"] = hanabi_v5
