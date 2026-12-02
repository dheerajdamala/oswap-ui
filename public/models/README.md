# OWASP 3D Models Directory

Place exported Blender `.glb` scene assets here for automatic loading by the website.

## Active Module Assets

- **A01:2025 Broken Access Control**: `public/models/broken-access-control.glb`
- **A02:2025 Security Misconfiguration**: `public/models/security-misconfiguration.glb`
- **A03:2025 Software Supply Chain Failures**: `public/models/software-supply-chain.glb`
- **A05:2025 Injection (SQL Injection)**: `public/models/sql-injection.glb`

You can also upload any `.glb` file directly from the website's **GLB Asset Loader** panel without placing it in this directory.

### Blender GLB Export Checklist

1. Run `blender/scripts/broken_access_control.py` inside Blender (or open `blender/projects/broken_access_control.blend`).
2. Verify the scene and NLA animation tracks:
   - `Normal_Authorized_Access`
   - `Unauthorized_Access_Attempt`
   - `Data_Exposure`
   - `Access_Control_Fix`
   - `Secure_Access`
3. Export via **File → Export → glTF 2.0 (.glb/.gltf)**:
   - **Format**: `glTF Binary (.glb)`
   - **Animation → Animation Mode**: `NLA Tracks`
   - **Animation → Merge Animations**: `NLA Track Name`
   - **Animation → Slide to Zero**: Enabled
4. Save to `public/models/broken-access-control.glb` and click **Load from public/models** in the app (or drag & drop into the uploader).
