# OWASP 3D Vulnerability Explorer

> **Understand the Attack. Visualize the Defence.**

An interactive 3D cybersecurity educational platform pairing procedural Blender scenes with a modular React + Three.js (`@react-three/fiber`) web explorer.

## Module 1 — A01:2025 Broken Access Control

Demonstrates:
- Authentication (`AuthN`) vs. Authorization (`AuthZ`)
- IDOR identifier tampering (`/api/users/101/profile` → `/api/users/102/profile`)
- Unauthorized data exposure of Bob's protected profile to an authenticated attacker
- Server-side ownership validation & deny-by-default mitigation (`HTTP 403 Forbidden`)
- Post-fix verification for legitimate user Alice

---

## Project Structure

```
owasp-3d-explorer/
├── blender/
│   ├── scripts/
│   │   └── broken_access_control.py   # Procedural Blender 4/5.3 scene + 5 NLA clips
│   └── projects/
│       └── broken_access_control.blend # Generated Blender project
├── public/
│   └── models/
│       └── README.md                  # Drop final broken-access-control.glb here
├── src/
│   ├── components/
│   │   ├── AnimationControls/
│   │   ├── ExplanationPanel/
│   │   ├── GLBUploader/
│   │   ├── ObjectInspector/
│   │   ├── SceneViewer/
│   │   └── Timeline/
│   ├── engine/
│   │   ├── AnimationController.ts
│   │   ├── CameraController.ts
│   │   ├── GLBLoader.ts
│   │   └── ObjectInteraction.ts
│   ├── hooks/
│   │   └── useModuleExplorer.ts
│   ├── modules/
│   │   ├── broken-access-control/
│   │   │   ├── animationMapping.ts
│   │   │   ├── config.ts
│   │   │   ├── content.ts
│   │   │   └── timeline.ts
│   │   ├── registry.ts
│   │   └── types.ts
│   ├── styles/
│   │   └── index.css
│   └── App.tsx
├── package.json
└── README.md
```

---

## 1. Generating & Exporting the Blender Scene

### Option A — Blender GUI
1. Open Blender (`4.x` or `5.3+`).
2. Open `blender/projects/broken_access_control.blend` (or run `blender/scripts/broken_access_control.py` from the **Scripting** workspace).
3. Inspect the scene, camera framing, lighting, timeline markers, and the 5 NLA tracks:
   - `Normal_Authorized_Access`
   - `Unauthorized_Access_Attempt`
   - `Data_Exposure`
   - `Access_Control_Fix`
   - `Secure_Access`
4. Export to GLB via **File → Export → glTF 2.0 (.glb/.gltf)**:
   - **Format**: `glTF Binary (.glb)`
   - **Transform**: `+Y Up` enabled
   - **Animation → Animation Mode**: `NLA Tracks`
   - **Animation → Merge Animations**: `NLA Track Name`
   - **Animation → Slide to Zero**: Enabled
5. Save the file to `public/models/broken-access-control.glb` (or anywhere on disk to upload via the web UI).

### Option B — Blender CLI
```powershell
blender --background --python blender/scripts/broken_access_control.py
```
To export directly from CLI after reviewing:
```powershell
blender --background --python blender/scripts/broken_access_control.py -- --export-glb public/models/broken-access-control.glb
```

---

## 2. Running the Interactive Website

```bash
cd owasp-3d-explorer
npm install
npm run dev
```

Open the local URL printed by Vite (typically `http://localhost:5173`).

### Loading Your Exported GLB
The app supports two loading workflows:
1. **Automatic / Public Directory**: Place `broken-access-control.glb` inside `public/models/` and click **Check public/models/** (or reload).
2. **Direct File Upload**: Drag and drop any `.glb` file into the **GLB Asset Integration & Diagnostics** panel (or click **Upload GLB File**).

If your Blender clip names differ from the defaults, use the **UI Action → Blender Clip Mapping** dropdowns to connect your exported clips to the 5 UI scenario buttons.

---

## 3. Adding Future OWASP Modules

1. Create `src/modules/<module-id>/` with `config.ts`, `animationMapping.ts`, `timeline.ts`, and `content.ts` implementing `VulnerabilityModuleConfig`.
2. Register the module in `src/modules/registry.ts`.
3. Place the module's exported GLB in `public/models/<module-id>.glb` or upload it in the UI.
