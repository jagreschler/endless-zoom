import argparse
import sys
from pathlib import Path

from endless_zoom.commands.align_project import AlignProject
from endless_zoom.commands.init_project import InitProject
from endless_zoom.commands.render_chain import RenderChain
from endless_zoom.commands.render_zoom import RenderZoom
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
    init.add_argument("--project")

    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            project_path = args.project
            if project_path is None:
                project_path = str(Path(args.folder) / "project.json")
            init_project = InitProject()
            init_project.call(
                folder=args.folder,
                project_path=project_path,
                reverse=args.reverse,
            )
            return
        if args.command == "align":
            align_project = AlignProject()
            align_project.call(project_path=args.project)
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
