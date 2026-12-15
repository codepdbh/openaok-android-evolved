# Auditoría del sistema de entrada

La tabla documenta la ruta observada en el código de v0.7.1. Los iconos son propuestas de interfaz. Su manifiesto indica `art_only` y las pruebas de Android corresponden al editor. Las teclas del panel se obtienen de la tabla de hotkeys preparada por upstream. Las combinaciones fijas se indican explícitamente. [Controles de v0.7.1](https://github.com/Zaydme/openaok/blob/v0.7.1/docs/guide/controls.md)

| Identificadores del catálogo | Entrada o función upstream | Contexto y condiciones observadas |
|---|---|---|
| `select_unit`, `select_multiple`, `selection_box` | `InputManager::ProcessEvent`, clic principal y arrastre. En touch, `hal/Touch` emite clic o arrastre. | Vista del mapa y entidades seleccionables. |
| `select_same_type`, `selection_add`, `selection_remove`, `clear_selection` | Doble clic, Ctrl o Shift con clic, manejo de tarjetas de selección y clic sobre el mapa en `ProcessEvent`. | Selección de unidades y de sus tarjetas. |
| `idle_villager`, `idle_military`, `town_center`, `focus_selection` | `NextIdleVillager`, `NextIdleMilitary`, `GoToBuilding`, `LookAt`. | Entidad propia y elegible. El mando tiene accesos para aldeanos, militares y centro urbano. |
| `group_1` a `group_9`, `assign_group` | `SelectGroup` (1–9), `AssignGroup` (Ctrl+1–9), Shift al recuperar para añadir y doble pulsación para centrar. | Selección propia elegible. La función de recuperación omite unidades ocultas por guarnición. |
| `group_10`, `expand_groups`, `all_*` | Conceptos de interfaz pendientes de enlace. | El despacho de teclas de grupo en v0.7.1 cubre 1–9. |
| `move`, `attack`, `gather`, `hunt`, `fish`, `mine`, `chop_wood`, `farm`, `trade`, `sea_trade` | Orden contextual mediante clic secundario o toque sostenido, `ProcessEvent`, intención y despacho en `ecs/Orders`. | La entidad elegida y el objetivo determinan la acción. Shift permite poner órdenes en cola. |
| `economic_buildings`, `military_buildings` y edificios del catálogo | `UIRenderer::BuildCommands` con `SwitchPage` y `Produce`. `RunCommand` inicia la colocación. | Constructor o edificio productor seleccionado, edad, civilización, coste, cola y disponibilidad según datos. |
| `placement_valid`, `placement_invalid`, `queue_building` | Previsualización y comprobaciones del motor al colocar. El gesto táctil upstream mueve la vista previa y coloca al soltar. | El concepto Evolved de confirmación explícita sigue pendiente de enlace. |
| `repair`, `buy`, `sell`, `shelter`, `back_to_work` | `CommandKind::Repair`, `Buy`, `Sell`, `TownBell`, `BackToWork` en el panel. | Trabajador y blanco reparable, mercado con recursos, o edificio con las acciones de refugio correspondientes. |
| `patrol`, `guard`, `follow`, `stop`, `garrison`, `ungarrison`, `delete_unit` | Acciones del panel despachadas por `InputManager::RunCommand`. | Unidad o edificio elegible. Patrullar, proteger, seguir y guarecer requieren objetivo. |
| `pack`, `deploy`, `disembark`, `heal`, `convert` | `Pack` con opción empaquetar o desplegar, `Unload`, `Heal`, `Convert`. | Trabuquetes, transportes y monjes respectivamente. El panel y las reglas filtran disponibilidad. |
| `formation_line`, `formation_staggered`, `formation_box`, `formation_flank`, `formation_disband` | `CommandKind::Formation`, `Disband`, `Core::Formation`. | Formación seleccionable según el panel. La enumeración tiene cuatro formaciones. |
| `stance_aggressive`, `stance_defensive`, `stance_hold`, `stance_no_attack` | `CommandKind::Stance` y `ecs/components/Combat.h`. | Unidad combatiente elegible. |
| `research`, `advance_age`, `tech_tree` | `CommandKind::Research`, `RunCommand`, `src/screens/TechTree.cpp`. | Edificio, requisitos y coste según datos. El árbol es una pantalla de consulta. |
| `minimap`, `zoom_in`, `zoom_out`, `next_notification` | `MinimapJump`, rueda o teclas Igual/Menos, y acceso de última notificación. `hal/Touch` admite desplazamiento con dos dedos y pellizco. | Interfaz de partida. El zoom es una mejora de OpenAoK. |
| `host`, `join`, `ready`, `chat`, `diplomacy` | `screens/Multiplayer.cpp`, `net/Lobby.cpp`, `ecs/Chat.cpp`, `ecs/Diplomacy.cpp`. | Lobby local, chat y reglas de partida. Los códigos de sala se tratan como concepto gráfico. |
| `campaign`, `objectives`, `scenario_editor`, `triggers` | Pantallas de campañas, estado de escenario y editor presentes en el árbol upstream. | Cobertura por icono pendiente de confirmar. El icono de triggers carece de prueba de ejecución. |

Otros identificadores del manifiesto incluyen lecturas del HUD y conceptos como movimiento rápido, retirada, varios tipos de formación o minimapa ampliado. Su presencia gráfica no acredita una acción upstream ni una asignación a alguna edición. Aunque `Hotkeys.h` contiene `kAttackGround`, ese identificador aislado no verifica un despacho jugable. El manifiesto es el inventario por identificador de SVG, PNG y alias. [Manifiesto](../../assets/evolved/controls/controls_manifest.json)
