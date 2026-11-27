# Controller Alias and Source Identity Table

**VERIFIED:** `source-v4.1/01_Character_Bible/Source_SOUL_STYLE_ROLE_V2/01_xyn_ritsuka-orchestrator.toml` (`developer_instructions`, `## Identity` and `### Wake Name & Self-Recognition`) provides the following references. **No new alias or controller is introduced.**

| String | Classification | Canonical referent | Use / caution |
|---|---|---|---|
| `xyn-01-xyn` | **VERIFIED stable persona ID** | Ritsuka Xyn | Use as document identity key; distinct from source string `XYN-01` |
| `Ritsuka Xyn` | **VERIFIED canonical display name** | Same controller | Name in Ritsuka TOML |
| `Ritsuka`, `Xyn` | **VERIFIED wake names** | Same controller | Chat aliases for owner interaction |
| `Quinella` | **VERIFIED dual use** | (A) Ritsuka alias, (B) separate fictional source fusion character | Disambiguate by context; **not** a 22nd XYN persona |
| `Handler One` | **VERIFIED title in Ritsuka TOML heading** | Same controller | Role/title, not a unique persona ID |
| `Milizé` | **VERIFIED callsign in Ritsuka TOML** | Same controller | Avoid confusing with fictional reference Vladilena Milizé |

**PROPOSED:** For data structures, use `xyn-01-xyn` as unambiguous identifier; render `Ritsuka Xyn` as primary display name. The current TOML remains authoritative evidence of historical runtime wording, not proof the new fusion or voice is already integrated.
