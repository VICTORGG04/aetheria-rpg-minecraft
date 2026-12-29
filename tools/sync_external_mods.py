#!/usr/bin/env python3
"""Sincroniza AetheriaRPG + mods opcionais + dependências transitivas Fabric 1.21.4.

Ações executadas:
  1. Copia `java-fabric/build/libs/aetheria-rpg-4.0.0.jar` para:
       - <repo>/AetheriaRPG-4.0.0-fabric-1.21.4.jar
       - ~/.minecraft/instances/AETHERIA_RPG/mods/AetheriaRPG-4.0.0-fabric-1.21.4.jar
       - ~/.minecraft/mods/AetheriaRPG-4.0.0-fabric-1.21.4.jar
  2. Espelha os mods de ~/.minecraft/instances/AETHERIA_RPG/mods/ e ~/.minecraft/mods/
     (preservando os 4 mods do usuário + fabric-api em ambos os diretórios).
  3. Inspeciona `fabric.mod.json` ("id", "provides", "depends") e `META-INF/jars/*.jar`
     recursivamente em TODOS os JARs de ambos os diretórios.
  4. Resolve e baixa dependências obrigatórias ausentes para Fabric 1.21.4 via API oficial
     Modrinth v2 (ex.: `fabric-language-kotlin`, `oneconfig`, `polycompose` e qualquer
     dependência transitiva), instalando em AMBOS os diretórios `mods/`.
  5. Verifica integridade ZIP (`testzip() is None`), espelhamento SHA-256 idêntico entre os
     dois diretórios e ZERO dependências `depends` não resolvidas.
"""
from __future__ import annotations

import hashlib
import io
import json
import shutil
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILT_JAR = ROOT / "java-fabric/build/libs/aetheria-rpg-4.0.0.jar"
JAR_NAME = "AetheriaRPG-4.0.0-fabric-1.21.4.jar"
ROOT_JAR = ROOT / JAR_NAME

INSTANCE_MODS = Path.home() / ".minecraft/instances/AETHERIA_RPG/mods"
GLOBAL_MODS = Path.home() / ".minecraft/mods"

MC_VERSION = "1.21.4"
LOADER = "fabric"
UA_HEADERS = {"User-Agent": "AetheriaRPG-ModSync/4.3 (Fabric-1.21.4)"}

# IDs fornecidos pelo ambiente Fabric/Java (não são JARs na pasta mods/)
BUILTIN_MOD_IDS = {"minecraft", "java", "fabricloader", "fabric-loader"}

# Mapa conhecido de mod_id (fabric.mod.json) -> slug Modrinth v2
KNOWN_MODRINTH_SLUGS = {
    "fabric-api": "fabric-api",
    "fabric": "fabric-api",
    "fabric-language-kotlin": "fabric-language-kotlin",
    "oneconfigv1": "oneconfig",
    "oneconfig": "oneconfig",
    "polycompose": "polycompose",
    "playeranimator": "playeranimator",
    "sodium": "sodium",
    "particle_effects": "particle-effects",
    "damagetint": "damagetint",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha512_file(path: Path) -> str:
    h = hashlib.sha512()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def http_get_json(url: str):
    req = urllib.request.Request(url, headers=UA_HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, dest: Path, expected_sha512: str | None = None):
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers=UA_HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp, tmp.open("wb") as out:
        shutil.copyfileobj(resp, out)
    if expected_sha512:
        got = sha512_file(tmp)
        if got.lower() != expected_sha512.lower():
            tmp.unlink(missing_ok=True)
            raise RuntimeError(f"SHA-512 mismatch para {dest.name}: obtido {got}, esperado {expected_sha512}")
    with zipfile.ZipFile(tmp) as zf:
        bad = zf.testzip()
        if bad is not None:
            tmp.unlink(missing_ok=True)
            raise RuntimeError(f"ZIP baixado corrompido ({dest.name}): {bad}")
    tmp.replace(dest)


def parse_jar_metadata_bytes(raw_bytes: bytes, label: str, depth: int = 0):
    """Extrai (provided_ids, depends_dict, mod_info, nested_count) de um JAR e seus META-INF/jars/*.jar."""
    provided: set[str] = set()
    depends: dict[str, str] = {}
    info = {"label": label, "id": None, "version": None, "provides": [], "depends": {}, "nested_ids": []}

    with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
        if depth == 0:
            bad = zf.testzip()
            if bad is not None:
                raise RuntimeError(f"JAR corrompido: {label} (entrada: {bad})")
        names = set(zf.namelist())
        if "fabric.mod.json" in names:
            fmj = json.loads(zf.read("fabric.mod.json").decode("utf-8"))
            mid = fmj.get("id")
            if mid:
                provided.add(mid)
                info["id"] = mid
            info["version"] = fmj.get("version")
            for p in fmj.get("provides") or []:
                if isinstance(p, str):
                    provided.add(p)
                    info["provides"].append(p)
            raw_deps = fmj.get("depends") or {}
            if isinstance(raw_deps, dict):
                for dep_id, ver_spec in raw_deps.items():
                    ver_str = ver_spec if isinstance(ver_spec, str) else ", ".join(map(str, ver_spec))
                    depends[dep_id] = ver_str
                    info["depends"][dep_id] = ver_str

        # Inspeciona JARs embutidos (JiJ / META-INF/jars/*.jar)
        for name in sorted(names):
            if name.startswith("META-INF/jars/") and name.endswith(".jar"):
                try:
                    n_prov, n_deps, n_info = parse_jar_metadata_bytes(zf.read(name), f"{label}!/{name}", depth + 1)
                    provided.update(n_prov)
                    if n_info["id"]:
                        info["nested_ids"].append(n_info["id"])
                    # Só propaga dependências externas de nested jars que não estejam satisfeitas internamente
                    for dk, dv in n_deps.items():
                        if dk not in provided:
                            depends.setdefault(dk, dv)
                except zipfile.BadZipFile:
                    # Alguns JARs embutidos são bibliotecas puras sem fabric.mod.json ou não-zip — ignora se não for zip válido
                    pass

    return provided, depends, info


def inspect_mods_dir(mods_dir: Path):
    """Inspeciona todos os JARs de um diretório mods/ e retorna (all_provided, unresolved, entries)."""
    all_provided: set[str] = set(BUILTIN_MOD_IDS)
    entries = []

    for jar in sorted(mods_dir.glob("*.jar")):
        raw = jar.read_bytes()
        prov, deps, info = parse_jar_metadata_bytes(raw, jar.name, depth=0)
        info["path"] = jar
        info["size"] = jar.stat().st_size
        info["sha256"] = sha256_file(jar)
        all_provided.update(prov)
        entries.append((info, deps))

    unresolved: dict[str, list[tuple[str, str]]] = {}
    for info, deps in entries:
        for dep_id, ver_spec in deps.items():
            if dep_id in all_provided:
                continue
            unresolved.setdefault(dep_id, []).append((info["label"], ver_spec))

    return all_provided, unresolved, entries


def resolve_modrinth_slug(dep_id: str) -> list[str]:
    candidates = []
    if dep_id in KNOWN_MODRINTH_SLUGS:
        candidates.append(KNOWN_MODRINTH_SLUGS[dep_id])
    if dep_id not in candidates:
        candidates.append(dep_id)
    alt = dep_id.replace("_", "-")
    if alt not in candidates:
        candidates.append(alt)
    return candidates


def pick_modrinth_version(dep_id: str):
    """Consulta Modrinth v2 API para Fabric 1.21.4 e retorna (slug, version_number, filename, url, sha512)."""
    params = urllib.parse.urlencode({
        "game_versions": json.dumps([MC_VERSION]),
        "loaders": json.dumps([LOADER]),
    })
    for slug in resolve_modrinth_slug(dep_id):
        url = f"https://api.modrinth.com/v2/project/{urllib.parse.quote(slug)}/version?{params}"
        try:
            versions = http_get_json(url)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                continue
            raise
        if not versions:
            continue
        # Prefere release mais recente; fallback para beta/alpha se não houver release
        ordered = sorted(
            versions,
            key=lambda v: (0 if v.get("version_type") == "release" else 1),
        )
        chosen = ordered[0]
        files = chosen.get("files") or []
        primary = next((f for f in files if f.get("primary")), files[0] if files else None)
        if not primary:
            continue
        sha512 = (primary.get("hashes") or {}).get("sha512")
        return slug, chosen.get("version_number"), primary["filename"], primary["url"], sha512

    # Fallback: busca via /v2/search no Modrinth
    search_url = "https://api.modrinth.com/v2/search?" + urllib.parse.urlencode({
        "query": dep_id,
        "facets": json.dumps([[f"versions:{MC_VERSION}"], [f"categories:{LOADER}"]]),
        "limit": 5,
    })
    hits = http_get_json(search_url).get("hits") or []
    for hit in hits:
        slug = hit.get("slug")
        if not slug:
            continue
        url = f"https://api.modrinth.com/v2/project/{urllib.parse.quote(slug)}/version?{params}"
        versions = http_get_json(url)
        if not versions:
            continue
        chosen = versions[0]
        files = chosen.get("files") or []
        primary = next((f for f in files if f.get("primary")), files[0] if files else None)
        if primary:
            sha512 = (primary.get("hashes") or {}).get("sha512")
            return slug, chosen.get("version_number"), primary["filename"], primary["url"], sha512
    return None


def mirror_dirs(src: Path, dst: Path):
    """Espelha todos os *.jar de src -> dst (sem deletar mods extras já existentes, sincroniza bidirecionalmente)."""
    src.mkdir(parents=True, exist_ok=True)
    dst.mkdir(parents=True, exist_ok=True)
    for jar in sorted(src.glob("*.jar")):
        target = dst / jar.name
        if not target.exists() or sha256_file(jar) != sha256_file(target):
            shutil.copy2(jar, target)
            print(f"  ↔ Espelhado {jar.name}: {src.name} -> {dst}")


def main():
    if not BUILT_JAR.is_file():
        sys.exit(f"❌ JAR compilado não encontrado: {BUILT_JAR}")

    INSTANCE_MODS.mkdir(parents=True, exist_ok=True)
    GLOBAL_MODS.mkdir(parents=True, exist_ok=True)

    # 1. Deploy do AetheriaRPG-4.0.0-fabric-1.21.4.jar nos 3 destinos
    print("▶ [1/4] Implantando AetheriaRPG-4.0.0-fabric-1.21.4.jar nos 3 destinos...")
    for dst in (ROOT_JAR, INSTANCE_MODS / JAR_NAME, GLOBAL_MODS / JAR_NAME):
        shutil.copy2(BUILT_JAR, dst)
        print(f"  ✓ {dst} ({dst.stat().st_size} bytes, SHA-256={sha256_file(dst)[:16]}...)")

    # 2. Sincronizar mods do usuário entre AETHERIA_RPG/mods e ~/.minecraft/mods
    print("▶ [2/4] Sincronizando mods entre instância AETHERIA_RPG/mods e ~/.minecraft/mods...")
    mirror_dirs(INSTANCE_MODS, GLOBAL_MODS)
    mirror_dirs(GLOBAL_MODS, INSTANCE_MODS)

    # 3. Fechamento transitivo de dependências via Modrinth v2 API
    print("▶ [3/4] Inspecionando dependências e resolvendo bibliotecas Fabric 1.21.4...")
    downloaded = []
    attempted: set[str] = set()
    for _round in range(10):
        _prov, unresolved, _entries = inspect_mods_dir(INSTANCE_MODS)
        if not unresolved:
            break
        progress = False
        for dep_id, requirers in sorted(unresolved.items()):
            if dep_id in attempted:
                continue
            attempted.add(dep_id)
            req_desc = ", ".join(f"{r} ({v})" for r, v in requirers)
            print(f"  🔎 Dependência ausente: '{dep_id}' (exigida por: {req_desc})")
            found = pick_modrinth_version(dep_id)
            if not found:
                print(f"  ❌ Não encontrado no Modrinth para Fabric {MC_VERSION}: {dep_id}")
                continue
            slug, ver_num, filename, dl_url, sha512 = found
            dest_inst = INSTANCE_MODS / filename
            dest_glob = GLOBAL_MODS / filename
            print(f"  ⬇ Baixando {slug} {ver_num} ({filename})...")
            download_file(dl_url, dest_inst, expected_sha512=sha512)
            shutil.copy2(dest_inst, dest_glob)
            downloaded.append((dep_id, slug, ver_num, filename, dest_inst.stat().st_size, sha256_file(dest_inst)))
            progress = True
        if not progress:
            break

    # Espelhamento final garantido
    mirror_dirs(INSTANCE_MODS, GLOBAL_MODS)
    mirror_dirs(GLOBAL_MODS, INSTANCE_MODS)

    # 4. Auditoria final nos DOIS diretórios
    print("▶ [4/4] Validando integridade ZIP, espelhamento e fechamento de dependências...")
    errors = []
    dir_snapshots = {}
    for label, d in (("AETHERIA_RPG/mods", INSTANCE_MODS), ("~/.minecraft/mods", GLOBAL_MODS)):
        prov, unres, entries = inspect_mods_dir(d)
        dir_snapshots[label] = {e[0]["label"]: e[0]["sha256"] for e in entries}
        print(f"\n📦 {label} ({len(entries)} JARs, {len(prov)} mod IDs fornecidos):")
        for info, deps in entries:
            loader_req = deps.get("fabricloader", "-")
            ext_deps = {k: v for k, v in deps.items() if k not in BUILTIN_MOD_IDS}
            print(
                f"  - {info['label']} ({info['size']/1024:.1f} KB) | id={info['id']} v={info['version']} "
                f"| loader={loader_req} | nested={len(info['nested_ids'])} | ext_deps={list(ext_deps.keys())}"
            )
        if unres:
            for dep_id, reqs in sorted(unres.items()):
                errors.append(f"{label}: dependência NÃO resolvida '{dep_id}' exigida por {reqs}")

    if dir_snapshots["AETHERIA_RPG/mods"] != dir_snapshots["~/.minecraft/mods"]:
        errors.append("Diretórios AETHERIA_RPG/mods e ~/.minecraft/mods não estão idênticos!")

    # Confere que os 3 JARs do Aetheria têm o mesmo SHA-256
    h_root = sha256_file(ROOT_JAR)
    h_inst = sha256_file(INSTANCE_MODS / JAR_NAME)
    h_glob = sha256_file(GLOBAL_MODS / JAR_NAME)
    if not (h_root == h_inst == h_glob):
        errors.append(f"SHA-256 divergente entre os 3 JARs do Aetheria: {h_root}, {h_inst}, {h_glob}")

    if downloaded:
        print("\n⬇ Bibliotecas baixadas nesta execução:")
        for dep_id, slug, ver_num, fname, sz, h in downloaded:
            print(f"  + {fname} ({sz/1024:.1f} KB, modrinth={slug}@{ver_num}, resolved={dep_id}, sha256={h[:16]}...)")

    if errors:
        print("\n❌ FALHA NA SINCRONIZAÇÃO DE MODS:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(
        f"\n✅ SINCRONIZAÇÃO COMPLETA! 3× {JAR_NAME} (SHA-256={h_root}) | "
        f"{len(dir_snapshots['AETHERIA_RPG/mods'])} JARs espelhados em ambos mods/ | "
        f"testzip()=OK | dependências não resolvidas=0"
    )


if __name__ == "__main__":
    main()
