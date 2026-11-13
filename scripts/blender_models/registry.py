"""Model registry shared by the definition modules and the renderer."""

MODELS = {}  # (category, name) -> dict(fn, scale, yaw, alpha)

_DEFAULT_YAW = {"monsters": -20, "heroes": -20, "buildings": 28, "projectiles": 0}


def model(category, name, scale=1.0, yaw=None, alpha=1.0):
    def wrap(fn):
        MODELS[(category, name)] = {
            "fn": fn,
            "scale": scale,
            "yaw": _DEFAULT_YAW[category] if yaw is None else yaw,
            "alpha": alpha,
        }
        return fn

    return wrap
