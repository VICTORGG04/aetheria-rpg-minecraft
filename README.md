# ⚔ Aetheria RPG v4.0.1 — Umbra Pyra, Bosses 3D & Quick-Cast Nativo (Minecraft Bedrock)

Addon completo de RPG otimizado para **iPhone/iPad (iOS)**, **Android** e **Windows 10/11**, com **Remake do Nether (Umbra Pyra)**, **Éter Celeste & Abismo Estelar em `BlockVolume`**, **4 Chefões 3D Não-Humanoides (256×256)**, **19 Itens 3D Handheld 32×32** e **Botões Quick-Cast Nativos compactos verticais no canto inferior direito (zero Cheats)**:
- **`AetheriaRPG.mcaddon`** — pacote único oficial (contém `AetheriaRPG_BP.mcpack` + `AetheriaRPG_RP.mcpack` na raiz)
- **`AetheriaRPG_BP.mcpack`** e **`AetheriaRPG_RP.mcpack`** — pacotes individuais caso prefira importar um por vez no iOS/Android
- **`AetheriaRPG-4.0.0-fabric-1.21.4.jar`** — **port Java Edition** (Fabric 1.21.4, Java 21) — só requer **Fabric API**, **zero GeckoLib**
- **`artefato-aetheria-rpg.html`** — Companion App Web sincronizado com **Explorador dos 4 Reinos**, **Simulador de Build 3D**, **Catálogo Completo**, **Guia Visual Android/iOS** e **Guia Java (Fabric)**

> **Compatibilidade:** Minecraft Bedrock **1.21.90+** com `@minecraft/server` **2.0.0** e `@minecraft/server-ui` **2.0.0** (**sem Beta APIs**, **sem Cheats** e **zero `runCommandAsync`**).  
> **Totais Bedrock (sincronizado v4.4):** **191 itens** (incl. 4 novos machados de batalha + 5 mochilas portáteis + 191 ícones HD `64×64`) · **14 blocos** · **15 entidades** · **186 receitas** · **3 `spawn_rules` Nether** · **4 features/feature_rules Nether** · **19 attachables 3D** · **4 chefões 3D (34–37 cubos)**.  
> **Java Edition:** Fabric **1.21.4** + Fabric API (sem GeckoLib, atualização **v4.4**) — ver seção [☕ Java Edition](#-java-edition--fabric-1214-aetheriarpg-400-fabric-1214jar).

---

## 🌌 Os 4 Reinos & Dimensões (Remake v4.0.1 em `BlockVolume`)

Viaje entre as dimensões usando o **Orbe dos Reinos (`aetheria:dimensional_compass`)** ou posicionando um **Núcleo de Portal Dimensional físico (`aetheria:portal_core_block`)** na sua base. Todas as estruturas agora são construídas com **`BlockVolume` + `dim.fillBlocks` fatiado por tick** (zero `runCommandAsync`) e spawn seguro `findOpenSpot`:

1. **🌍 Reino de Aetheria (Overworld — Nv 1+)**
   - Vila Inicial com Ancião Rowan, Mercadora Mira e Treinador Kael; minérios de **Âmbar**, **Aço Rochoso**, **Mithril** e **Adamantita**; **Fenda Arcana** de 5 ondas; Chefões 3D **Golem Ancestral (36 cubos · Nv 3+)** e **Rainha Sombria (34 cubos · Nv 8+)**.
2. **🔥 Umbra Pyra — Remake Completo do Nether (Nv 5+)**
   - **8 blocos dimensionais** (incluindo `pyra_obsidian`, `ash_crust`, `soul_magma_crystal` luz 13 e `ignis_ore` luz 9) com **4 features & feature_rules naturais** no Nether.
   - **3 monstros com spawn natural (`spawn_rules` em superfície e subsolo)**: **Demônio das Brasas (`cinder_demon`)**, **Rastejador de Magma (`magma_crawler`, aracnídeo 6 patas)** e **Ceifador de Almas (`soul_reaper`, espectro flutuante)**.
   - **Catedral Abobadada à prova de subsolo** (varredura de caverna Y=38..90, domo de ar escavado, 8 pilares, braseiros de fogo azul das almas, altar central e 4 corredores) guardada por **Ignaroth, Balrog Dracônico das Cinzas (`ignis_overlord`, 37 cubos 3D · 650 HP)** — dropa a **Espada Infernal de Ignis 3D**!
3. **☁✨ Éter Celeste (Arquipélago Flutuante — Nv 8+)**
   - **4 ilhas flutuantes cônicas invertidas** ligadas por **pontes em arco**, **Árvore Gigante de Cristal Âmbar** e pilares de cristal; gravidade etérea leve com **resgate automático anti-queda**; **Minério de Éter** (`aetheria:aether_ore`) → **Essência de Éter**; **Sentinelas Celestes (`aether_valkyrie`)** e as relíquias **Lança Astral 3D (`aether_lance`)** e **Manto Alado (`aether_wings_chestplate`)**.
4. **🌌 Abismo Estelar (Vazio Exterior do End — Nv 12+)**
   - **Cidadela Estelar do Vazio** com 4 bastiões externos + arena central, **Espectros do Vazio (`void_wraith`)** e o Chefão Final **Ophanim do Eclipse (`eclipse_archon`, 36 cubos 3D · 820 HP)** — dropa a relíquia suprema **Lâmina Celestial 3D**!

---

## 👹 4 Chefões 3D Não-Humanoides + Poderes Especiais

Todos os 4 chefões possuem modelos 3D não-humanoides dedicados (texturas **256×256 HD** e animações `idle`/`move`/`attack` em `RP/animations/bosses.animation.json`) e **2 poderes especiais telegrafados** cada via `tickBossPowers(tick)`:
- **Titã Colossal de Runas (`ancient_golem`)** — **36 cubos** (núcleo oco, martelo rúnico, anel orbital de 4 obeliscos)
- **Balrog Dracônico das Cinzas (`ignis_overlord`)** — **37 cubos** (crânio dracônico com mandíbula e 4 chifres, asas flamejantes, lâmina de magma e cauda)
- **Imperatriz Espectral do Vórtice (`shadow_queen`)** — **34 cubos** (vórtice sem pernas, coroa, 4 braços e leques de 6 lâminas)
- **Ophanim do Eclipse (`eclipse_archon`)** — **36 cubos** (singularidade central, 4 asas celestes e anéis oculares contrarrotativos)

---

## 📱 Jogabilidade Mobile v4.0.1

- **⚡ Quick-Cast Nativo compacto no canto inferior direito (Zero Cheats!)**:
  - Botões **⚡1** (ouro) e **⚡2** (ametista) de **35×35 px (−25%)**, **empilhados na vertical** (⚡2 sobre ⚡1) ancorados em `bottom_right` (`hud_screen.json`) usando binding nativo **`hotbar_items`** (slots 9 e 8 — zero `/scriptevent`) — ocupam menos da tela durante o combate.
  - Ao tocar, `playerHotbarSelectedSlotChange` dispara a Magia Rápida 1 ou 2 imediatamente e **retorna automaticamente ao slot da sua arma**! Use `!aetheria qtokens` para restaurar os emblemas nos slots 8/9 quando quiser.
  - Fallback por gesto preservado: **pular agachado = ⚡1** · **agachar caindo = ⚡2** · **agachar + usar arma/amuleto**.
- **🗡 21 Ícones 32×32 HD + 19 Itens 3D Handheld**:
  - Todas as 8 classes recebem automaticamente sua **arma 3D exclusiva Estágio 1** (`aetheria:<classe>_1_arma`) em vez de itens vanilla, com geometria 3D voxel, texturas 64×64 e animações em 1ª/3ª pessoa (`items_3d.animation.json`).
- **🧭 HUD Card RPG Top-Left 9-Slice Fixo**:
  - Margem segura para Dynamic Island / notch, alertas/combos dentro do próprio card e 3 modos (`Completo`, `Compacto`, `Oculto`).
- **🛡 Armadura de Classe Virtual Evolutiva**: bônus automáticos por estágio (Nv 1–9 / 10–19 / 20+) somando com armaduras de minério; conjuntos 3D opcionais pelo Treinador.
- **⚒ Forja Rúnica Mobile & 🌀 Fenda Arcana**: reforje armas até `✦ MÍTICO +5` (+75% poder) com 4 elementos e encare 5 ondas na Fenda Arcana.

---

## 📱 Como instalar e atualizar no Android

> Requer **Minecraft Bedrock 1.21.90+** (Play Store). Sem Beta APIs e sem Cheats.

1. Baixe `AetheriaRPG.mcaddon` (ou os `.mcpack` separados) para o aparelho.
2. **Importação direta:** toque no `.mcaddon` e escolha abrir com o Minecraft (ou **Configurações → Armazenamento → Importar** dentro do jogo).
3. Crie/edite o mundo → **Packs de Comportamento** → ative **Aetheria RPG v4.0.1 — Comportamento** (o de Recursos ativa junto).
4. **Comandos (sem cheats):** `!aetheria help | classes | skills | stats | tree | sub | emote | perf | diag | qtokens | boss | queen`.
5. **Performance no Android:** Pingente de Performance → preset **Baixo** (2–4 GB RAM), **Médio** ou **Alto**.
6. **Atualizar da v3.x:** a v4.0.1 usa UUIDs v4 novos (`aetheria-v4-`) para upgrade limpo — desative o pack v3 no mundo e ative o **v4.0.1**.

---

## 📲 Como instalar no iPhone / iPad (iOS)

### ⭐ Método 1 — Importação Direta (Recomendado)
1. Envie `AetheriaRPG.mcaddon` para o iPhone e localize-o no app **Arquivos (Files)**.
2. Confirme que o nome termina exatamente em `.mcaddon` (sem `.zip` escondido).
3. Segure o dedo em `AetheriaRPG.mcaddon` → **Compartilhar** → **Minecraft**.
4. No mundo, ative **Aetheria RPG v4.0.1 — Comportamento** (Recursos ativa junto automaticamente).

### 📝 Método 2 — Truque do App Notas
1. No app **Arquivos**, copie `AetheriaRPG.mcaddon` (ou os `.mcpack` individuais).
2. Cole dentro de uma nota no **Apple Notes**, toque no anexo → **Compartilhar** → **Minecraft**.

### 📁 Método 3 — Pastas Manuais (`com.mojang`)
- Copie as pastas **extraídas** `AetheriaRPG_BP` e `AetheriaRPG_RP` (com `manifest.json` na raiz) para `behavior_packs/` e `resource_packs/` em `No Meu iPhone > Minecraft > games > com.mojang`.

---

## ☕ Java Edition — Fabric 1.21.4 (`AetheriaRPG-4.0.0-fabric-1.21.4.jar`, atualização v4.4)

Port nativo para **Minecraft Java Edition 1.21.4** (Fabric Loader **≥0.16.14**; **≥0.19.5** ao usar o pacote completo com DamageTint/OneConfig/PolyCompose, Yarn `1.21.4+build.8`, Java 21) em `java-fabric/`. Única dependência obrigatória do Aetheria: **Fabric API `0.119.4+1.21.4`** — **zero GeckoLib** (os 15 modelos de entidade, incluindo os 4 bosses de 36/37/34/36 cubos, usam `EntityModel` nativo).

- **Jar pronto:** `AetheriaRPG-4.0.0-fabric-1.21.4.jar` (**1.635,2 KB** / 1.674.420 bytes, 144 classes / 97 intermediary Java 21, SHA-256 `a718b65aea4ae700450d8eb633c97fa3ac1532dc4839e800fe636b1dfa194e17`) — solte em `mods/` do seu perfil Fabric (Launcher Oficial, Prism Launcher ou SKlauncher).
- **Conteúdo:** **223 itens** (194 itens Ultra-HD 64×64 + 14 blocos HD 32×32 + 15 spawn eggs) · **5 texturas 3D de mochila vestida 64×64** · **62 camadas de armadura vestida Ultra-HD 256×128** (31 conjuntos) · **15 entidades** · **28 armas corpo-a-corpo clássicas (`minecraft:item/handheld`)** (incluindo **8 machados reais `AxeItem`** e **29 armas melee em tamanho real vanilla**) + **12 relíquias/armas 3D (`display_context`)** · **189 receitas** · **10 features naturais** · **2 dimensões reais** (`aetheria:aether` altura 256, `aetheria:void_realm` altura 128) + Umbra Pyra no Nether.
- **Novidades Java + Bedrock + Artefato v4.4:**
  - **Espadas, Adagas, Lança & Martelos Full-Size (`16×16 → 4× NEAREST 64×64`):** todas as **29 armas melee** (7 espadas avulsas, 8 adagas, `aether_lance`, 5 martelos de guerra e 8 machados de batalha) redesenhadas em grade pixel-art `16×16` canto-a-canto (`(0,0)→(63,63)`, tamanho vanilla completo na mão e na hotbar, sem encolhimento).
  - **8 Machados de Batalha Reais (`ReforgeableAxeItem extends AxeItem`):** corrigido bug que renderizava/registrava machados do Guerreiro como espadas; agora todos os 8 machados (`guerreiro_{1,2,3}_arma`, `machado_do_guerreiro`, `aco_axe`, `mithril_axe`, `adamantita_axe`, `ignis_battleaxe`) são **`AxeItem` verdadeiros** na tag `minecraft:axes` (nunca `swords`), suportam reforja `+0→+5`, possuem silhueta geométrica de lâmina de machado verificada (`head/handle ≥ 4.20×`, guarda permanente `≥ 2.1×`) e também existem no Bedrock/Artefato.
  - **Sophisticated Backpacks Nativas (`[B]` Mochila + 5 Tiers + 3 Upgrades + Modelo 3D Vestido):**
    - **5 tiers craftáveis:** *Couro* (27 slots / 9×3), *Ferro* (36 / 9×4), *Ouro* (45 / 9×5), *Diamante* (54 / 9×6) e *Netherita* (54 / 9×6, à prova de fogo + Ímã embutido) com persistência nativa (`DataComponentTypes.CONTAINER`) e proteção anti-dupe/anti-nesting.
    - **3 upgrades instaláveis (mão secundária + botão direito na mochila):** **Ímã (`backpack_magnet_upgrade`)**, **Alimentação Automática (`backpack_feeding_upgrade`)** e **Bancada Portátil (`backpack_crafting_upgrade`)** (Agachar + Botão Direito).
    - **Render 3D nas costas (`BackpackFeatureRenderer`):** exibe a mochila real (`textures/entity/backpack/<tier>.png` 64×64) nas costas do jogador; resource pack **`CreateSophBackpacks.zip`** (557.473 bytes, SHA-256 `cb63a5a33c142ce588f1df020c7d4615f57f0e312064e03d4e7901060803905d`) instalado e validado em ambos `resourcepacks/` (`~/.minecraft/instances/AETHERIA_RPG/resourcepacks/` e `~/.minecraft/resourcepacks/`).
    - **Sincronizado no Bedrock:** 5 mochilas portáteis com formulário `@minecraft/server-ui` (`backpackForm`) + persistência em dynamic property JSON e 4 novos machados de batalha.
  - **Guardas Permanentes Anti-Regressão (`tools/validate_java_fabric.py` v4.4):** valida automaticamente Full Real Size (`29/29`), Axe-Is-Never-A-Sword (`8/8` tag + `ReforgeableAxeItem` + silhueta geométrica `≥ 2.1×`) e Backpacks (`223/223` itens, `194/194` PNGs `64×64`, `5/5` entity PNGs `64×64`, `189` receitas e `CreateSophBackpacks.zip` íntegro nos 2 `resourcepacks/`).
- **Novidades Java v4.3 (incluídas):**
  - **Texturas Ultra-HD Mipmap-Clean (`tools/hd_equipment_gen.py`):** **182/182 itens em `64×64`**, **62/62 camadas de armaduras vestidas em `256×128`** (4× resolução UV vanilla) e **14/14 blocos em `32×32`** (`alpha==0` limpo sem bleed para Sodium 0.6.13) — ícones 64×64 também sincronizados automaticamente com o Bedrock RP.
  - **Árvore de Talentos RPG Interativa (`[J]`, 24 nós em `SkillTree` + `SkillTreeScreen`):** 4 ramos × 6 tiers (**Fúria Bélica**, **Fluxo Astral**, **Bastião Imortal**, **Senda do Caçador**) com keystones Tier-6 (*Ascensão Suprema*, *Ressonância Cósmica*, *Égide da Fênix*, *Soberano dos Reinos*), bônus reais no gameplay (dano, crítico, velocidade, vida, mana, esquiva, *Bênção do Forjador* `+4/+8/+12%` no Martelo Rúnico, ressurreição da Fênix), pontos por nível (`1 + (Nv-1) + floor(Nv/5)×2`) e reset (`↺ Resetar` / `/aetheria respec`).
  - **24 Habilidades + 8 Ultimates Tier-3 + 3º Slot Quick-Cast `⚡3 [V]`:** expandido de 16 para **24 magias** (`RpgSkill`: 8 básicas + 8 avançadas + **8 Ultimates Tier-3**), brilho mítico (`hasGlint`) em itens reforjados `+4/+5` e seletor com 3 abas no Menu `[K]` para equipar qualquer habilidade em `⚡1 [R]`, `⚡2 [G]` e `⚡3 [V]`.
  - **Números Flutuantes de Dano 3D→2D (`HitDamageOverlay`):** popups elementais coloridos (`-24`, `✦ CRIT -52!`) projetados na tela em cada acerto físico, mágico ou elemental.
  - **Integração Nativa Opcional (`suggests` + 4 bridges isoladas em `compat/`):**
    - **PlayerAnimator `2.0.5+1.21.4`** — **12 animações customizadas** em `assets/aetheria/player_animations/aetheria_skills.json` sincronizadas em multiplayer (`PlayPlayerAnimPayload`).
    - **Sodium `0.6.13+mc1.21.4`** — detecção segura + texturas Ultra-HD mipmap-clean.
    - **ParticleEffects `1.4.0+1.21.4`** — bursts elementais client-side + partículas ativas em magias.
    - **DamageTint `3.7.4+1.21.4`** — variantes visuais (`CRIT`/`EXPLOSION`/`MAGIC`/`MELEE`) + sincronização automática de dependências Fabric 1.21.4 (`fabric-language-kotlin`, `OneConfig`, `PolyCompose`) via `tools/sync_external_mods.py`.
  - **Artefato Web v4.3 (`artefato-aetheria-rpg.html`):** Simulador 3D com escala dinâmica para armaduras `256×128` e armas `64×64`, **Árvore de Talentos interativa de 24 nós** com cálculo ao vivo de atributos e chance de reforja, e seletor de **24 magias (`[R]`/`[G]`/`[V]`)**.
- **Novidades Java v4.2 (incluídas):**
  - **Martelo Rúnico progressivo `+0 → +5` (`ReforgeSystem`):** melhora qualquer arma (corpo-a-corpo ou à distância: `+2` dano/nível) ou peça de armadura (`+1` defesa/nível + `+0.5` resistência em `+3..+5`) na mão secundária/hotbar com chances progressivas (`95% → 80% → 65% → 45% → 28%`, ampliadas pela *Bênção do Forjador*), custo de XP + minério + drop de monstro, **modo inspeção agachado** (sem consumir) e **falha segura que nunca destrói o item**.
  - **24 armas corpo-a-corpo em estilo clássico (`minecraft:item/handheld`):** todas as 12 armas melee avulsas e 12 armas melee de classe renderizam no formato clássico diagonal do Minecraft via `minecraft:model` direto (preservando os 12 modelos 3D `display_context` de relíquias e armas à distância T1).
  - **Seleção livre de habilidades (`RpgSkill` + `EquipSkillPayload`):** combine qualquer uma das 24 magias nos 3 atalhos pelo Menu RPG `[K]` ou por `/aetheria bind <1|2|3> <skill_id>`.
- **Novidades Java v4.1 (incluídas):**
  - **15 entidades com atlas box-UV reempacotado:** todos os 4 bosses, 8 mobs hostis e 3 NPCs (293 cubos / 1.758 faces) convertidos para box-UV nativo do Java 1.21.4 (zero rostos distorcidos, zero faces vazias e animações alinhadas ao chão).
  - **31 conjuntos de armadura customizados MC 1.21.4 (`EquipmentAsset`):** 7 conjuntos avulsos + 24 de classe (`111` peças `CustomArmorItem`, zero `ArmorMaterials` vanilla), 62 camadas vestidas Ultra-HD 256×128 (`humanoid/` + `humanoid_leggings/`), 111 ícones Ultra-HD 64×64, **buffs/debuffs exclusivos por classe/tier** (`ArmorSetEffects`) e tooltips detalhados em PT-BR.
  - **17 armas à distância reais (`RangedWeapons`):** 9 cajados/varinhas mágicos (projéteis/AoE + mana), 4 instrumentos sônicos de Bardo (dano + buffs em aliados) e 4 arcos especiais disparando `ArrowEntity` reais (T3 em leque de 3 flechas) sem exigir flechas vanilla.
  - **4 abas criativas dedicadas (Página 2 via seta ▸):** **Armas (46)**, **Armaduras (111)**, **Blocos & Minérios (25)** e **Relíquias & Invocação (41)** — **223/223 itens (100%)**, zero faltando e zero duplicatas.
  - **HUD RPG −20% no canto superior esquerdo `(2, 2)`:** escala `0.8×` para liberar espaço da Boss Bar, com badge de SP disponível (`✦ X SP`) e badges Quick-Cast `⚡1 [R]`, `⚡2 [G]` e `⚡3 [V]` em 100% no canto inferior direito.
  - **Loot tables de entidades limpas:** zero `survives_explosion` nas 8 loot tables de entidades (fim dos avisos de `explosion_radius` no log 1.21.4).
- **Controles:** `R` = ⚡1 Quick-Cast · `G` = ⚡2 Quick-Cast · `V` = ⚡3 Quick-Cast / Ultimate Tier-3 · `B` = Abrir Mochila (Sophisticated Backpacks) · `J` = Árvore de Talentos (24 nós) · `K` = Menu RPG (inclui seletor de 24 magias) · `H` = modo do HUD (Completo/Compacto/Oculto) · slots **8/9** = emblemas Quick-Cast com snap-back para a arma. Comandos: `/aetheria help | class | tree [invest <node>] | respec | skill <1|2|3> | bind <1|2|3> <skill_id> | skills | realm | stats | qtokens | boss`.
- **Observação:** a primeira visita a um reino constrói o santuário de uma vez (pode dar uma leve travadinha no 1º teleporte).

### Instalação (requer conta Microsoft com Minecraft: Java Edition licenciado)
**Launcher Oficial:**
1. Rode a 1.21.4 uma vez no Launcher oficial e feche.
2. Execute o instalador do Fabric (`fabricmc.net/use/installer`) → Client → 1.21.4 → Loader 0.19.5+ (ou 0.16.14+ se usar apenas Aetheria + Fabric API) → Install.
3. Baixe a **Fabric API** para 1.21.4 (Modrinth/CurseForge).
4. Copie `AetheriaRPG-4.0.0-fabric-1.21.4.jar` + o JAR da Fabric API (e, opcionalmente, PlayerAnimator, Sodium, ParticleEffects e DamageTint + suas bibliotecas `fabric-language-kotlin`, `OneConfig` e `PolyCompose`) para `.minecraft/mods` (Windows `%APPDATA%\.minecraft\mods`, Linux `~/.minecraft/mods`, macOS `~/Library/Application Support/minecraft/mods`).
5. Selecione o perfil **fabric-loader-1.21.4** → Jogar.

**Prism Launcher / SKlauncher:**
1. Crie uma instância **1.21.4** com Mod Loader **Fabric** (0.20.1 / ≥0.19.5) e **Java 21**.
2. Instale os 9 JARs (sincronizáveis automaticamente via `python3 tools/sync_external_mods.py`): `AetheriaRPG-4.0.0-fabric-1.21.4.jar`, `fabric-api-0.119.4+1.21.4.jar`, `player-animation-lib-fabric-2.0.5+1.21.4.jar`, `sodium-fabric-0.6.13+mc1.21.4.jar`, `ParticleEffects-1.4.0+1.21.4+fabric.jar`, `damagetint-3.7.4+1.21.4.jar`, `fabric-language-kotlin-1.14.4+kotlin.2.5.0.jar`, `OneConfig-1.21.4-fabric-1.11.0.jar` e `polycompose-1.21.4-fabric-3.1.3.jar`.
3. Inicie o jogo e confira as 4 abas do Aetheria na Página 2 do Inventário Criativo (seta ▸), `[J]` Árvore de Talentos e `[V]` Ultimate Tier-3.

---

## 📚 Créditos — mods, bibliotecas e ferramentas utilizadas

Este projeto é um trabalho independente feito por fãs e **não é afiliado à Mojang/Microsoft**. Minecraft é uma marca de seus respectivos donos.

**Dependências obrigatórias (Java/Fabric)**
| Projeto | Uso no Aetheria |
|---|---|
| **Fabric Loader** (≥0.16.14, MIT) | Carregador de mods da edição Java |
| **Fabric API** (0.119.4+1.21.4, Apache-2.0) | API obrigatória do port Java |

**Integrações opcionais (Java — presentes quando o jogador instala os mods)**
| Mod | Versão usada nos testes |
|---|---|
| **Player Animation Library** (`playeranimator`) | 2.0.5+1.21.4 — animações/emotes do jogador |
| **Sodium** | 0.6.13+mc1.21.4 — renderização performática (sugerido) |
| **Particle Effects** | 1.4.0+1.21.4 — efeitos de partículas |
| **DamageTint** | 3.7.4+1.21.4 — variantes visuais de dano |
| **Fabric Language Kotlin** | 1.14.4+kotlin.2.5.0 — dependência do DamageTint |
| **OneConfig** | 1.21.4-fabric-1.11.0 — telas/configuração (pacote completo) |
| **PolyCompose** | 1.21.4-fabric-3.1.3 — UI/configuração (pacote completo) |
| **Sophisticated Backpacks** | compatibilidade — mochilas no pacote completo (tecla B) |

**Ferramentas de build:** Fabric Loom 1.17.21, Gradle 9.6, Yarn mappings (1.21.4), JDK 21 e Python 3 + Pillow (geração de texturas/packs Bedrock). **GeckoLib não é utilizado** — os modelos 3D Java usam `EntityModel` nativo.

**Bedrock:** nenhum mod de terceiros é incluído — packs próprios (Behavior/Resource Pack + Script API). O recurso de emotes é implementação própria inspirada em mods de animação de jogador. As licenças de cada projeto citado pertencem aos seus autores originais.

---

## 🛠 Como recompilar e validar

```bash
python3 tools/build_addon.py
python3 tools/validate_addon.py
cp AetheriaRPG_BP/scripts/main.js /tmp/main_v4_check.mjs && node --check /tmp/main_v4_check.mjs && rm /tmp/main_v4_check.mjs
python3 tools/build_java_fabric.py      # Java: gradle build (Loom 1.17.21, Gradle 9.6, JDK 21+) + cópia do JAR + validação
python3 tools/sync_external_mods.py     # Java: implanta nos 3 destinos, espelha mods/ e resolve dependências via Modrinth v2
python3 tools/validate_java_fabric.py   # Java: SUPER-validação v4.4 (Full-Size 29/29, 8 Machados AxeItem, Backpacks + CreateSophBackpacks.zip, Ultra-HD, 24 nós, 24 magias)
python3 tools/make_artifact.py
```

> O Gradle 9.6 local exige **Fabric Loom 1.17.21** (Loom 1.18+ pede Gradle 9.7+, 1.19 pede 9.8+, 1.20 pede 9.9+).

> ⚠️ **Regra do projeto:** toda modificação no mod deve ser implementada também no artefato (`artefato-aetheria-rpg.html`) na mesma tarefa — ver `AGENTS.md`. Nunca entregar o mod sem regenerar o artefato por último.
