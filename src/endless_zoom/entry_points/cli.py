import argparse
import sys

from endless_zoom.commands.align_project import AlignProject
from endless_zoom.commands.init_project import InitProject
from endless_zoom.commands.render_blend import RenderBlend
from endless_zoom.commands.render_chain import RenderChain
from endless_zoom.commands.render_zoom import RenderZoom
from endless_zoom.commands.serve_gui import ServeGui
from endless_zoom.errors.zoom_error import ZoomError


def main(argv=None):
    parser = argparse.ArgumentParser(prog="endless-zoom")
    subparsers = parser.add_subparsers(dest="command", required=True)

    zoom = subparsers.add_parser("zoom")
    zoom.add_argument("outer")
    zoom.add_argument("inner")
    zoom.add_argument("--scale", type=float, required=True)
    zoom.add_argument("--center-x", type=float, required=True)
    zoom.add_argument("--center-y", type=float, required=True)
    zoom.add_argument("--duration", type=float, required=True)
    zoom.add_argument("--fps", type=int, required=True)
    zoom.add_argument("--output", required=True)

    loop = subparsers.add_parser("loop")
    loop.add_argument("project")
    loop.add_argument("--duration", type=float, required=True)
    loop.add_argument("--fps", type=int, required=True)
    loop.add_argument("--output", required=True)

    align = subparsers.add_parser("align")
    align.add_argument("project")

    init = subparsers.add_parser("init")
    init.add_argument("folder")
    init.add_argument("--reverse", action="store_true")
    init.add_argument("--project", default="project.json")

    blend = subparsers.add_parser("blend")
    blend.add_argument("project")
    blend.add_argument("--seconds-per-photo", type=float, default=5)
    blend.add_argument("--fps", type=int, default=24)
    blend.add_argument("--output", required=True)

    gui = subparsers.add_parser("gui")
    gui.add_argument("--port", type=int, default=0)
    gui.add_argument("--no-browser", action="store_true")

    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            init_project = InitProject()
            init_project.call(
                folder=args.folder,
                project_path=args.project,
                reverse=args.reverse,
            )
            return
        if args.command == "align":
            align_project = AlignProject()
            align_project.call(project_path=args.project)
            return
        if args.command == "gui":
            serve_gui = ServeGui()
            open_browser = args.no_browser is False
            serve_gui.call(port=args.port, open_browser=open_browser)
            return
        if args.command == "blend":
            render_blend = RenderBlend()
            render_blend.call(
                project_path=args.project,
                seconds_per_photo=args.seconds_per_photo,
                fps=args.fps,
                output_path=args.output,
            )
            return
        if args.command == "loop":
            render_chain = RenderChain()
            render_chain.call(
                project_path=args.project,
                duration=args.duration,
                fps=args.fps,
                output_path=args.output,
            )
            return
        render_zoom = RenderZoom()
        render_zoom.call(
            outer_path=args.outer,
            inner_path=args.inner,
            scale=args.scale,
            center_x=args.center_x,
            center_y=args.center_y,
            duration=args.duration,
            fps=args.fps,
            output_path=args.output,
        )
    except ZoomError as error:
        print(error.message, file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    sys.exit(main())
