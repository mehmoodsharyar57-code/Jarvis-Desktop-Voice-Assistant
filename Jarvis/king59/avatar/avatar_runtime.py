"""Optional Panda3D GLB viewer for a floating, always-on-top avatar window.

The viewer plays animation clips embedded in a rigged GLB. A static GLB is
shown as a 3D model but cannot produce skeletal facial/body motion by itself.
Automatic rigging and viseme generation require a rigged source model and are
reported as unavailable rather than silently faked.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


class AvatarRuntimeError(RuntimeError):
    pass


def run_avatar_viewer(model_path: str | Path, *, width: int = 520, height: int = 620) -> None:
    model = Path(model_path).expanduser().resolve()
    if not model.is_file() or model.suffix.lower() != ".glb":
        raise AvatarRuntimeError("براہِ کرم درست GLB ماڈل منتخب کریں۔")
    try:
        from direct.showbase.ShowBase import ShowBase
        from direct.actor.Actor import Actor
        from panda3d.core import WindowProperties, AmbientLight, DirectionalLight, Vec4, Vec3
        import panda3d_gltf  # noqa: F401 - registers the glTF loader
    except ImportError as exc:
        raise AvatarRuntimeError(
            "3D Viewer کے لیے Panda3D اور panda3d-gltf درکار ہیں۔"
        ) from exc

    class FloatingAvatar(ShowBase):
        def __init__(self):
            ShowBase.__init__(self)
            props = WindowProperties()
            props.setTitle("59 KING • JARVIS Floating Avatar")
            props.setSize(width, height)
            props.setUndecorated(True)
            props.setZOrder(WindowProperties.ZTop)
            self.win.requestProperties(props)
            self.setBackgroundColor(0.015, 0.025, 0.055, 0.0)
            self.disableMouse()
            self.camera.setPos(0, -4.2, 1.2)
            self.camera.lookAt(0, 0, 0.8)
            ambient = AmbientLight("avatar-ambient")
            ambient.setColor(Vec4(0.55, 0.62, 0.78, 1))
            ambient_np = self.render.attachNewNode(ambient)
            self.render.setLight(ambient_np)
            key = DirectionalLight("avatar-key")
            key.setColor(Vec4(0.95, 0.88, 0.72, 1))
            key_np = self.render.attachNewNode(key)
            key_np.setHpr(-35, -35, 0)
            self.render.setLight(key_np)
            self.actor = Actor(str(model))
            self.actor.reparentTo(self.render)
            self.actor.setScale(1.0)
            self.actor.setPos(0, 0, -0.25)
            clips = list(self.actor.getAnimNames())
            if clips:
                self.actor.loop(clips[0])
            else:
                self.actor.setH(180)
            self.taskMgr.add(self._idle_motion, "jarvis-avatar-idle")
            self._phase = 0.0

        def _idle_motion(self, task):
            self._phase += globalClock.getDt()
            self.actor.setH(180 + 3.0 * __import__("math").sin(self._phase * 0.7))
            return task.cont

    globalClock = None
    from panda3d.core import ClockObject
    globalClock = ClockObject.getGlobalClock()
    app = FloatingAvatar()
    app.run()


def main() -> int:
    parser = argparse.ArgumentParser(description="59 KING JARVIS floating GLB avatar viewer")
    parser.add_argument("model")
    parser.add_argument("--width", type=int, default=520)
    parser.add_argument("--height", type=int, default=620)
    args = parser.parse_args()
    run_avatar_viewer(args.model, width=args.width, height=args.height)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
