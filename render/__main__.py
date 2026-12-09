import sys

from .brand import LayoutError
from .layouts import render_post

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Uso: python -m render <pasta-do-post | post.json> [...]")
    if sys.argv[1] == "--board":  # python -m render --board saida.png  (quadro de paleta e tipografia)
        from .board import render_board
        render_board(sys.argv[2])
        print("ok", sys.argv[2])
        sys.exit(0)
    code = 0
    for arg in sys.argv[1:]:
        try:
            for f in render_post(arg):
                print("ok", f)
        except LayoutError as e:
            print(f"ERRO de layout em {arg}: {e}", file=sys.stderr)
            code = 1
    sys.exit(code)
