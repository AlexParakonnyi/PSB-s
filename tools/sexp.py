"""Минимальный разбор S-выражений KiCad: текст -> вложенные списки, поиск блоков, пины символов."""
import re

TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+')


def parse(text):
    """Возвращает дерево: списки, строки в кавычках остаются с кавычками (чтобы писать обратно без потерь)."""
    stack, cur = [], []
    for m in TOKEN.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append(cur)
            cur = []
        elif t == ")":
            done = cur
            cur = stack.pop()
            cur.append(done)
        else:
            cur.append(t)
    return cur


def dump(node, indent=0):
    """Дерево -> текст S-выражения (табами, как пишет KiCad)."""
    if not isinstance(node, list):
        return node
    pad = "\t" * indent
    if all(not isinstance(c, list) for c in node):
        return pad + "(" + " ".join(node) + ")"
    head = [c for c in node if not isinstance(c, list)]
    # атомы до первого списка остаются в строке заголовка
    first_list = next(i for i, c in enumerate(node) if isinstance(c, list))
    out = pad + "(" + " ".join(node[:first_list])
    for c in node[first_list:]:
        if isinstance(c, list):
            out += "\n" + dump(c, indent + 1)
        else:
            out += "\n" + "\t" * (indent + 1) + c
    return out + "\n" + pad + ")"


def unq(s):
    return s[1:-1].replace('\\"', '"') if s.startswith('"') else s


def q(s):
    return '"' + str(s).replace('"', '\\"') + '"'


def find(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def first(node, name):
    r = find(node, name)
    return r[0] if r else None


def lib_symbols(path):
    """Файл .kicad_sym -> {имя: дерево символа}."""
    tree = parse(open(path, encoding="utf-8").read())[0]
    return {unq(s[1]): s for s in find(tree, "symbol")}


def flatten(symbols, name):
    """Символ с (extends ...) -> самостоятельный: графика и пины родителя, свойства потомка."""
    sym = symbols[name]
    ext = first(sym, "extends")
    if not ext:
        return sym
    parent = flatten(symbols, unq(ext[1]))
    pname = unq(parent[1])
    props = {unq(p[1]): p for p in find(sym, "property")}
    out = []
    for c in parent:
        if isinstance(c, list) and c[0] == "property":
            out.append(props.pop(unq(c[1]), c))
        elif isinstance(c, list) and c[0] == "symbol":
            sub = list(c)
            sub[1] = q(unq(c[1]).replace(pname, name, 1))
            out.append(sub)
        else:
            out.append(c)
    out[1] = q(name)
    out[2:2] = []
    return out + list(props.values())


def pins(sym):
    """Пины символа: [(номер, имя, x, y, угол, тип, unit)] в координатах библиотеки (Y вверх)."""
    res = []
    for sub in find(sym, "symbol"):
        unit = int(unq(sub[1]).rsplit("_", 2)[-2])
        for p in find(sub, "pin"):
            at = first(p, "at")
            res.append((unq(first(p, "number")[1]), unq(first(p, "name")[1]), float(at[1]), float(at[2]),
                        int(float(at[3])) if len(at) > 3 else 0, p[1], unit))
    return res
