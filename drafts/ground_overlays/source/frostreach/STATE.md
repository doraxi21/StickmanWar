# STATE — ground_overlay_frostreach

- Phase: review
- Owner request: bottom ground overlay for Frostreach, 2560x1440 full PNG, top transparent, bottom ~40% ground, flat with cracks/roughness; use as gameplay interaction layer and movement bound reference.
- Route: dreamina-canvas / dreamina_gpt_image_2_5_flare, 12 credits. Node `node_dbn31qhbha`, submit `714fa80c-3f53-4a5b-944f-b7b3e493bf1f`, resource `d8529ada-d7eb-429f-92b4-fbf545507c8c`, sha256 `2c64b8fe6e30a1ce63dd3267c23000fd58705d61907544d03103021e78be1ea8`.
- Postprocess: magenta keyed to transparent in-project (`drafts/ground_overlays/source/frostreach/export_overlay.py`).
- Output: `assets/ground_overlays/frostreach_ground.png`, manifest/provenance. Ground bbox [0,870,2559,1439], height 570px (39.58%).
- Isolation: object riêng, không ghi đè background/map cũ.
- Next: owner visual verdict.