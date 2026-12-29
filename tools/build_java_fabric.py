#!/usr/bin/env python3
"""Compila o port Java Edition (Fabric 1.21.4) e copia o JAR final para a raiz do projeto.

Uso:
    python3 tools/build_java_fabric.py            # gradle build + cópia + validação
    python3 tools/build_java_fabric.py --no-validate

Variáveis de ambiente opcionais:
    JAVA_HOME  JDK 21+ (padrão: JBR do Android Studio, se existir)
    GRADLE     executável do Gradle 9.6+ (padrão: dist do wrapper local ou `gradle` no PATH)
"""
import glob, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ = ROOT / "java-fabric"
VERSION = "4.0.0"
MC = "1.21.4"
OUT = ROOT / f"AetheriaRPG-{VERSION}-fabric-{MC}.jar"
DEFAULT_JBR = Path.home() / ".local/share/android-studio/jbr"


def find_gradle():
    if os.environ.get("GRADLE"):
        return os.environ["GRADLE"]
    hits = sorted(glob.glob(str(Path.home() / ".gradle/wrapper/dists/gradle-9.*-bin/*/gradle-9.*/bin/gradle")))
    if hits:
        return hits[-1]
    found = shutil.which("gradle")
    if found:
        return found
    sys.exit("❌ Gradle 9.6+ não encontrado (defina GRADLE=/caminho/para/gradle)")


def main():
    env = dict(os.environ)
    if "JAVA_HOME" not in env and DEFAULT_JBR.is_dir():
        env["JAVA_HOME"] = str(DEFAULT_JBR)
    if env.get("JAVA_HOME"):
        env["PATH"] = str(Path(env["JAVA_HOME"]) / "bin") + os.pathsep + env.get("PATH", "")
    gradle = find_gradle()
    print(f"▶ {gradle} build --no-daemon  (JAVA_HOME={env.get('JAVA_HOME', 'sistema')})")
    r = subprocess.run([gradle, "build", "--no-daemon"], cwd=PROJ, env=env)
    if r.returncode != 0:
        sys.exit(f"❌ gradle build falhou (exit {r.returncode})")
    built = PROJ / "build/libs" / f"aetheria-rpg-{VERSION}.jar"
    if not built.is_file():
        sys.exit(f"❌ JAR não gerado: {built}")
    shutil.copy2(built, OUT)
    print(f"✅ {OUT.name} ({OUT.stat().st_size} bytes)")
    if "--no-validate" not in sys.argv:
        v = subprocess.run([sys.executable, str(ROOT / "tools/validate_java_fabric.py"), str(OUT)])
        sys.exit(v.returncode)


if __name__ == "__main__":
    main()
