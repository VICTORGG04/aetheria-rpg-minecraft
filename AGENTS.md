# Regras do projeto — Aetheria RPG (Minecraft Bedrock)

## ⚠️ Regra obrigatória: mod COM artefato sincronizados

**Toda modificação** no mod (BP/RP, scripts, itens, entidades, receitas,
dimensões, UI/HUD, textos) **deve ser implementada também no artefato**
(`artefato-aetheria-rpg.html`, gerado por `tools/make_artifact.py`) antes da
entrega. Nunca entregar o mod sem regenerar e validar o artefato na mesma tarefa.

Pipeline obrigatório após qualquer mudança:

```bash
python3 tools/build_addon.py        # reconstrói BP/RP + .mcpack/.mcaddon
python3 tools/validate_addon.py     # validação estrutural dos packs
node --check <cópia do main.js>     # sintaxe do script principal
python3 tools/make_artifact.py      # SEMPRE regenerar o artefato por último
# validar o artefato: sem placeholders %%, JS embutido válido (node --check)
```

Se uma mudança alterar contagens/versões/compatibilidade, atualize também
`README.md` (e o hub/sessão no CEREBRO) na mesma tarefa.

## Contexto rápido

- Alvo: Minecraft Bedrock **1.21.90+**, Script API estável 2.x (sem Beta APIs).
- Geradores: `tools/build_addon.py` (packs + `MAIN_JS`), `tools/ui_layout_gen.py`
  (HUD/ícones), `tools/dimensions_gen.py` (reinos), `tools/arte.py` e
  `tools/correcoes.py` (pós-processamento), `tools/make_artifact.py` (artefato).
- Saídas finais: `AetheriaRPG.mcaddon`, `AetheriaRPG_BP.mcpack`,
  `AetheriaRPG_RP.mcpack`, `AetheriaRPG-4.0.0-fabric-1.21.4.jar` (port Java em
  `java-fabric/`, build Gradle 9.6 + JDK 21) e `artefato-aetheria-rpg.html`.
- Salvar o trabalho relevante no vault CEREBRO
  (`/home/ingrid-cavalcante/Documentos/CEREBRO`, projeto `minecraft-adons`)
  antes da resposta final, sem duplicar notas.
