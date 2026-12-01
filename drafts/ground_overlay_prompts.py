import json, subprocess, sys, pathlib
base = pathlib.Path('drafts')
p1 = base/'ground_overlay_ember_desert'/'prompt.txt'
p2 = base/'ground_overlay_frostreach'/'prompt.txt'
p1.write_text("""Create exactly ONE wide landscape image (16:9 aspect), 2560x1440 pixel art composition.

Style: premium 16-bit pixel art (SNES era), crisp visible chunky pixels, limited palette, strong silhouettes, 3-tone cel shading, no smooth gradients, no blur, no anti-aliasing. No characters, no stickmen, no units, no health bars, no UI, no text, no letters, no numbers, no logo, no watermark, no border, no frame.

Subject: bottom ground overlay for an "Ember Desert" side-view stickman strategy battlefield. The bottom 40% of the image is a flat horizontal sandy ground strip running the full width, suitable as the main gameplay/interaction terrain. The ground is mostly flat but has natural roughness: a few cracks in dry earth, small scattered stones, subtle bumps, and sparse texture details. Warm desert palette - sand beige, ochre, terracotta, muted grey-brown rock, darker soil in cracks.

CRITICAL: The top 60% of the image must be a completely flat, solid, uniform magenta background (#FF00FF) with no texture, no gradient, no objects, no clouds. The ground occupies only the bottom ~40%. The horizon/ground top edge should be a clear readable pixel-art edge against the magenta. No shadows cast onto the magenta area.
""", encoding='utf-8')
p2.write_text("""Create exactly ONE wide landscape image (16:9 aspect), 2560x1440 pixel art composition.

Style: premium 16-bit pixel art (SNES era), crisp visible chunky pixels, limited palette, strong silhouettes, 3-tone cel shading, no smooth gradients, no blur, no anti-aliasing. No characters, no stickmen, no units, no health bars, no UI, no text, no letters, no numbers, no logo, no watermark, no border, no frame.

Subject: bottom ground overlay for a "Frostreach" side-view stickman strategy battlefield. The bottom 40% of the image is a flat horizontal snowy/frozen ground strip running the full width, suitable as the main gameplay/interaction terrain. The ground is mostly flat but has natural roughness: a few ice cracks, small scattered frozen stones, subtle snow bumps, and sparse texture details. Cold snow palette - snow white, ice blue, slate grey, muted blue shadows, darker frozen cracks.

CRITICAL: The top 60% of the image must be a completely flat, solid, uniform magenta background (#FF00FF) with no texture, no gradient, no objects, no clouds. The ground occupies only the bottom ~40%. The horizon/ground top edge should be a clear readable pixel-art edge against the magenta. No shadows cast onto the magenta area.
""", encoding='utf-8')
print('ok')
