# STATE — ground_overlays_flat

- Phase: build/review
- Owner feedback: bản smooth vẫn hơi gồ ghề; cần bớt chi tiết và phẳng hơn.
- Route: deterministic in-project (`drafts/ground_overlays/flat/flatten_overlays.py`), không Dreamina, 0 credit.
- Contract: 2560x1440 RGBA, alpha/bbox giữ nguyên từ overlay gốc, output riêng `assets/ground_overlays_flat/`.
- Params: median 15, Gaussian 3.0, wide blur 14, keep original 0.05, quantize 18 colours, dither none.
- Built outputs: `assets/ground_overlays_flat/ember_desert_ground_flat.png` and `frostreach_ground_flat.png`, each with manifest/provenance and `_preview.png`.
- Verified: alpha/bbox/height unchanged; unique colours reduced to 18; detail ratio 0.073178 -> 0.032001 (Ember) and 0.081992 -> 0.035876 (Frostreach), lower than the previous smooth variant.
- Next: owner visual verdict.
