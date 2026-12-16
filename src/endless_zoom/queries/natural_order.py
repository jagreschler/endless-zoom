import re


class NaturalOrder:
    def call(self, name):
        pieces = []
        for piece in re.split(r"(\d+)", name):
            if piece.isdigit():
                pieces.append(int(piece))
            else:
                pieces.append(piece.casefold())
        return pieces
