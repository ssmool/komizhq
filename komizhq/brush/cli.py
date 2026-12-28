"""Command-line interface for processing without a GUI."""
import argparse
import json
from .adaptive import adaptive_brush
from .masks import MaskRegistry

def main(argv=None):
    parser=argparse.ArgumentParser(prog="komizhq-brush",description="KABA — KomizHQ Adaptive Brush Algorithm")
    sub=parser.add_subparsers(dest="command",required=True)
    draw=sub.add_parser("draw",help="Process an image")
    draw.add_argument("input")
    draw.add_argument("output")
    for flag, default, type_ in [
        ("base-range",20,int),("max-range",240,int),("brightness",50,float),
        ("shadows",55,float),("sharpness",60,float),("brush-intensity",100,float),
        ("brush-oiliness",40,float),("brush-precision",45,float),("seed",42,int),
        ("abstraction",88,float),("palette-size",44,int),("contour-strength",75,float)]:
        draw.add_argument("--"+flag,default=default,type=type_)
    draw.add_argument("--mode",choices=["reconstruct","legacy"],default="reconstruct")
    draw.add_argument("--mask",action="append",default=[],help="May be repeated")
    draw.add_argument("--mask-strength",default=70,type=float)
    draw.add_argument("--load-plugin",action="append",default=[],help="Installed, trusted entry point")
    sub.add_parser("masks",help="List bundled extensions")
    args=parser.parse_args(argv)
    registry=MaskRegistry()
    if args.command=="masks":
        print("\n".join(registry.names()))
        return 0
    kw=vars(args).copy()
    kw.pop("command")
    source=kw.pop("input")
    target=kw.pop("output")
    masks=kw.pop("mask")
    try:
        for name in kw.pop("load_plugin"):
            registry.load_installed(name)
        result=adaptive_brush(source,target,masks=masks,registry=registry,**kw)
    except (ValueError, TypeError, OSError) as exc:
        parser.exit(2,f"Error: {exc}\n")
    print(json.dumps(result.to_dict(),ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
