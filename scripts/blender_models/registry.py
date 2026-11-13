"""Model registry shared by the definition modules and the renderer."""

MODELS = {}  # (category, name) -> dict(fn, scale, yaw, forward, alpha)

_DEFAULT_YAW = {"monsters": -20, "heroes": -20, "buildings": 28, "projectiles": 0}


# Degrees about Z that turn a model to face -Y, the exported "forward".
# Projectiles are authored flying toward +X.
_DEFAULT_FORWARD = {"monsters": 0, "heroes": 0, "buildings": 0, "projectiles": -90}


def model(category, name, scale=1.0, yaw=None, alpha=1.0, forward=None):
    """Register a model.

    `yaw` poses it for the sprite render; `forward` is for authors who built
    it facing some other way (beasts face -X, so they pass forward=90).
    """
    def wrap(fn):
        MODELS[(category, name)] = {
            "fn": fn,
            "scale": scale,
            "yaw": _DEFAULT_YAW[category] if yaw is None else yaw,
            "forward": _DEFAULT_FORWARD[category] if forward is None else forward,
            "alpha": alpha,
        }
        return fn

    return wrap
