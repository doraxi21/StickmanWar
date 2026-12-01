# STATE — ground_overlays_smooth

- Phase: build/review
- Owner request: làm mịn và giảm chi tiết overlay đất xuống mức vừa phải, từ overlay có sẵn, không ghi đè bản cũ.
- Route: deterministic in-project (`drafts/ground_overlays_smooth/smooth_overlays.py`), không Dreamina, 0 credit.
- Contract: 2560x1440 RGBA, alpha mask giữ nguyên từ overlay gốc, output riêng `output/ground_overlays_smooth/`.
- Params moderate: median size 7, Gaussian radius 1.2, blend 25% original / 75% filtered, quantize 36 colours, dither none.
- Built outputs: `output/ground_overlays_smooth/ember_desert_ground_smooth.png` and `frostreach_ground_smooth.png`, each with manifest/provenance and a composite `_preview.png`.
- Verified: alpha mask unchanged, ground bbox/height unchanged, 2560x1440, unique colours reduced to 36; detail ratio 0.073178 -> 0.068703 (Ember) and 0.081992 -> 0.074265 (Frostreach).
- Next: owner visual verdict.
