"""Leitor de arquivos BOM da Apple (Archive.bom / Bom), somente leitura.

Formato (big-endian), conforme documentado pelo projeto bomutils:

    BOMHeader  "BOMStore" | version | numberOfBlocks | indexOffset | indexLength
               | varsOffset | varsLength
    BlockTable count | (address, length) * count       -> bloco i = ponteiro i
    Vars       count | (index u32, nameLen u8, name) * count
    "Paths"    -> BOMTree "tree" | version | child | blockSize | pathCount | u8
    BOMPaths   isLeaf u16 | count u16 | forward u32 | backward u32
               | (index0 u32, index1 u32) * count
               folha:  index0 -> BOMPathInfo1 (id u32, index u32 -> PathInfo2)
                       index1 -> BOMFile (parent u32, nome terminado em \\0)
               ramo:   index0 -> BOMPaths filho
    PathInfo2  type u8 | ? u8 | arch u16 | mode u16 | uid u32 | gid u32
               | mtime u32 | size u32 | ? u8 | checksum u32
               | linkNameLen u32 | linkName
"""
from __future__ import annotations

import struct
from dataclasses import dataclass
from pathlib import Path

TYPE_NAMES = {1: "file", 2: "dir", 3: "link", 4: "dev"}


class BOMError(Exception):
    pass


@dataclass
class BOMEntry:
    path: str
    type: str
    mode: int
    uid: int
    gid: int
    mtime: int
    size: int
    checksum: int | None
    link: str | None = None


class BOMReader:
    def __init__(self, data: bytes):
        if data[:8] != b"BOMStore":
            raise BOMError("assinatura BOMStore ausente")
        self.data = data
        (_ver, _nblocks, idx_off, _idx_len, vars_off, _vars_len) = struct.unpack_from(
            ">6I", data, 8)
        (count,) = struct.unpack_from(">I", data, idx_off)
        self.blocks = [struct.unpack_from(">II", data, idx_off + 4 + 8 * i) for i in range(count)]
        self.vars = {}
        (nvars,) = struct.unpack_from(">I", data, vars_off)
        pos = vars_off + 4
        for _ in range(nvars):
            (index, nlen) = struct.unpack_from(">IB", data, pos)
            pos += 5
            name = data[pos:pos + nlen].decode("ascii", "replace")
            pos += nlen
            self.vars[name] = index

    @classmethod
    def open(cls, path: Path) -> "BOMReader":
        return cls(Path(path).read_bytes())

    def block(self, index: int) -> bytes:
        if index <= 0 or index >= len(self.blocks):
            raise BOMError(f"índice de bloco inválido: {index}")
        addr, length = self.blocks[index]
        return self.data[addr:addr + length]

    def _paths_node(self, index: int):
        b = self.block(index)
        is_leaf, count, forward, backward = struct.unpack_from(">HHII", b, 0)
        pairs = [struct.unpack_from(">II", b, 12 + 8 * i) for i in range(count)]
        return is_leaf, forward, pairs

    def entries(self, tree_name: str = "Paths") -> list[BOMEntry]:
        if tree_name not in self.vars:
            raise BOMError(f"variável '{tree_name}' não encontrada; vars={list(self.vars)}")
        tree = self.block(self.vars[tree_name])
        if tree[:4] != b"tree":
            raise BOMError("bloco de árvore sem assinatura 'tree'")
        (_version, child, _bsize, _pcount) = struct.unpack_from(">IIII", tree, 4)

        node = child
        is_leaf, forward, pairs = self._paths_node(node)
        guard = 0
        while not is_leaf:
            if not pairs:
                return []
            node = pairs[0][0]
            is_leaf, forward, pairs = self._paths_node(node)
            guard += 1
            if guard > 64:
                raise BOMError("árvore BOM profunda demais / corrompida")

        names: dict[int, tuple[int, str]] = {}
        raw: list[tuple[int, bytes]] = []
        seen = set()
        while True:
            for index0, index1 in pairs:
                info1 = self.block(index0)
                file_id, info2_idx = struct.unpack_from(">II", info1, 0)
                fb = self.block(index1)
                (parent,) = struct.unpack_from(">I", fb, 0)
                name = fb[4:].split(b"\0", 1)[0].decode("utf-8", "replace")
                names[file_id] = (parent, name)
                raw.append((file_id, self.block(info2_idx)))
            if not forward or forward in seen:
                break
            seen.add(forward)
            is_leaf, forward, pairs = self._paths_node(forward)

        def full_path(fid: int) -> str:
            parts = []
            cur = fid
            depth = 0
            while cur in names and depth < 256:
                parent, name = names[cur]
                parts.append(name)
                if parent == 0 or parent == cur:
                    break
                cur = parent
                depth += 1
            return "/".join(reversed(parts))

        result = []
        for fid, info2 in raw:
            typ, _u0, _arch, mode, uid, gid, mtime, size = struct.unpack_from(">BBHHIIII", info2, 0)
            checksum = None
            link = None
            if len(info2) >= 27:
                (checksum,) = struct.unpack_from(">I", info2, 23)
            if typ == 3 and len(info2) >= 31:
                (lnl,) = struct.unpack_from(">I", info2, 27)
                link = info2[31:31 + lnl].split(b"\0", 1)[0].decode("utf-8", "replace")
            result.append(BOMEntry(
                path=full_path(fid), type=TYPE_NAMES.get(typ, str(typ)), mode=mode,
                uid=uid, gid=gid, mtime=mtime, size=size,
                checksum=checksum if typ == 1 else None, link=link))
        result.sort(key=lambda e: e.path)
        return result


def read_bom(path: Path) -> list[BOMEntry]:
    return BOMReader.open(path).entries()


def write_tsv(entries: list[BOMEntry], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("path\ttype\tmode\tuid/gid\tsize\tchecksum\tlink\n")
        for e in entries:
            fh.write(f"{e.path}\t{e.type}\t{e.mode:o}\t{e.uid}/{e.gid}\t{e.size}\t"
                     f"{'' if e.checksum is None else e.checksum}\t{e.link or ''}\n")


def read_tsv(path: Path) -> list[dict]:
    rows = []
    with Path(path).open("r", encoding="utf-8") as fh:
        header = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            vals = line.rstrip("\n").split("\t")
            rows.append(dict(zip(header, vals)))
    return rows
