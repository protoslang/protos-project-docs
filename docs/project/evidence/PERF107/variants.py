#!/usr/bin/env python3
"""variants.py NAME [LIBDIR]: variants/NAME, a copy of protos/lib/source with Main.protos."""
import pathlib, shutil, sys
here = pathlib.Path(__file__).resolve().parent
name = sys.argv[1]
lib = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else here / "roots/base/protos/lib/source"
target = here / "variants" / name
shutil.rmtree(target, ignore_errors=True)
shutil.copytree(lib, target / "source")
s = target / "source"
(s / "lexer/module.protos").rename(s / "lexer/Lexer.protos")
(s / "parser/module.protos").rename(s / "parser/Parser.protos")
p = s / "parser/Parser.protos"
p.write_text(p.read_text().replace('"std:source/lexer"', '"../lexer/Lexer.protos"'))
main = (here / "Main.protos").read_text()
(target / "Main.protos").write_text(main.replace("@LEXER@", "./source/lexer/Lexer.protos").replace("@ENGINE@", "./source/internal/ParserEngine.protos"))
