import black
from soundstage import *


def capture():
    hook()
    black.start()
    black.icons()
    black.tunnel()
    black.glass()
    black.drumset()
    black.darkharmony()
    black.performance()
    black.finale()
    np.savez("score.stems.npz", **buses, **{"ducks__" + k: v for k, v in ducks.items()})
    log("stems stored")


if __name__ == "__main__":
    capture()
