# Quaternius Farm Animal Pack — CC0 1.0

Author: Quaternius. The pack was released in June 2018 and is explicitly
licensed under Creative Commons CC0 1.0 Universal on both author pages:

- https://quaternius.com/packs/farmanimal.html
- https://quaternius.itch.io/lowpoly-animated-animals

License and legal text: https://creativecommons.org/publicdomain/zero/1.0/

`manifest.json` records the source-page hashes, original archive and FBX
hashes, conversion settings, output hashes and preview hashes for each file.
The pack-specific CC0 notice applies to these assets.

## Converted files

Horse, Cow, Llama and Pug were converted from the original FBX files with
Three.js 0.180.0 FBXLoader and GLTFExporter. The skeleton and the original
`Armature|Idle` action are preserved; the exported clip is named `idle`.
Other actions and FBX userData are omitted.

The matching source OBJ/MTL files specify opaque materials (`d 1.000000`).
Conversion restores opacity 1 where the old FBX transparency convention
would otherwise make the model invisible. Geometry and material colours
are unchanged. PNG previews are rendered from the converted GLBs.
