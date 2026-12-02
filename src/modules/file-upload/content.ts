import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const FILE_UPLOAD_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Sneaking a Loaded Tool Inside a Box Labeled "Fragile Photo"',
  simpleAnalogy:
    'If a mailroom believes whatever sticker is slapped on the outside of a package (`Content-Type: image/png`) and plugs the contents straight into the store’s main electrical panel, anyone can mail in a rogue switch disguised as a portrait.',
  simpleTakeaway:
    'Check actual binary magic bytes, re-encode images, rename files to random UUIDs, and store uploads outside the executable web root.',
  technicalSummary:
    'Unrestricted File Upload lets attackers upload executable scripts (`.php`, `.jsp`, `.html`/SVG XSS, polyglots) by spoofing `Content-Type` headers or filenames (`shell.php.jpg`) into web-served directories.',
  technicalMechanics: [
    'Attacker spoofs HTTP `Content-Type: image/jpeg` while body holds executable code.',
    'App trusts `file.mimetype` and writes `req.file.originalname` directly into `/public/uploads/`.',
    'Requesting `/uploads/shell.php` executes server code or triggers Stored XSS in-origin.',
  ],
  developerDetection: [
    'Verify whether uploads inspect actual file magic bytes (`file-type` / `libmagic`) vs trusting client `mimetype` or extension.',
    'Check if uploaded files keep original filenames or live inside executable web-root folders.',
  ],
  developerPrevention: [
    'Verify binary magic signatures (`file-type`), strip metadata/re-encode images (`sharp`), and enforce strict size limits.',
    'Assign random UUID keys and serve from an isolated CDN/object-storage origin with `X-Content-Type-Options: nosniff`.',
  ],
};

export const FILE_UPLOAD_CODE_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'upl-vuln',
    label: 'Vulnerable: Trusting file.mimetype + originalname',
    mode: 'vulnerable',
    actionId: 'disguised-webshell',
    defaultInput: 'shell.php (Content-Type: image/jpeg)',
    queryTemplate: 'fs.writeFileSync(`/var/www/public/uploads/${file.originalname}`, file.buffer)',
    lines: [
      { lineNumber: 1, code: 'if (!["image/png", "image/jpeg"].includes(file.mimetype)) throw 400;', seekSec: 1.5, actionId: 'disguised-webshell', highlightObjects: ['Upload_API_Handler'], variableState: { clientHeader: 'image/jpeg (SPOOFED!)' }, explanation: 'Server trusts attacker-controlled HTTP header without inspecting bytes.' },
      { lineNumber: 2, code: 'await fs.writeFile(`./public/uploads/${file.originalname}`, file.buffer);', seekSec: 5.2, actionId: 'disguised-webshell', highlightObjects: ['Public_Upload_Bucket', 'Uploaded_File_Archive'], variableState: { savedAs: './public/uploads/shell.php' }, explanation: 'Original dangerous extension saved right inside executable public folder.' },
      { lineNumber: 3, code: '// GET /uploads/shell.php?c=id -> Web_Exec_Engine runs shell!', seekSec: 5.0, actionId: 'remote-shell-exec', highlightObjects: ['Web_Exec_Engine', 'Webshell_Exec_Beacon', 'Malicious_Uploader'], variableState: { execResult: 'Remote Webshell Active' }, explanation: 'Web server executes uploaded script on direct URL visit.' },
    ],
  },
  {
    id: 'upl-safe',
    label: 'Fixed: Magic Bytes + Re-Encode + Isolated Bucket',
    mode: 'fixed',
    actionId: 'verify-upload-quarantined',
    defaultInput: '<?php system($_GET["c"]); ?>',
    queryTemplate: 'await fileTypeFromBuffer(buf) -> sharp(buf).png() -> s3.putObject(uuid)',
    lines: [
      { lineNumber: 1, code: 'const kind = await fileTypeFromBuffer(file.buffer); // Checks binary magic bytes', seekSec: 2.0, actionId: 'fix-magic-isolation', highlightObjects: ['MIME_Magic_Inspector'], variableState: { detectedMagic: 'undefined / text (NOT PNG)' }, explanation: 'Rejects disguised scripts immediately regardless of HTTP headers.' },
      { lineNumber: 2, code: 'const cleanPng = await sharp(file.buffer).png().toBuffer(); // Re-encodes pixels', seekSec: 4.0, actionId: 'verify-upload-quarantined', highlightObjects: ['MIME_Magic_Inspector', 'Isolated_Bucket_Shield'], variableState: { key: 'uuidv4 + ".png"', bucket: 'non-exec-cdn' }, explanation: 'Re-encoding destroys polyglot payloads and isolated bucket never executes scripts.' },
    ],
  },
];

export const FILE_UPLOAD_SECTIONS: EducationalSection[] = [
  { id: 'upload-intro', stepNumber: 1, title: 'Why Client Filenames & Headers Lie', subtitle: 'Content-Type is attacker-controlled', summary: 'HTTP `Content-Type` and extensions like `.jpg` are plain strings supplied by the client—never proof of real file format.', keyPoints: [{ heading: 'Header Spoofing', detail: 'Any curl/Burp request can label PHP or HTML as `image/png`.' }, { heading: 'Path Traversal in Filenames', detail: 'Original filenames can also inject `../` to overwrite files!' }], linkedActionId: 'normal-image-upload' },
  { id: 'upload-mechanics', stepNumber: 2, title: 'Webshell & Polyglot Uploads', subtitle: 'Disguising code inside uploads', summary: 'When uploaded files land inside a script-executing directory (`public/uploads`), attackers execute them directly via GET.', keyPoints: [{ heading: 'Double Extensions', detail: '`shell.php.jpg` tricks naive `includes(".jpg")` checks on legacy server configs.' }, { heading: 'HTML/SVG XSS Uploads', detail: 'Uploading `.svg` served from the app origin triggers Same-Origin XSS immediately.' }], linkedActionId: 'disguised-webshell' },
  { id: 'upload-impact', stepNumber: 3, title: 'Impact: Webshell RCE & Stored Origin XSS', subtitle: 'From profile photo to full takeover', summary: 'Executed scripts grant RCE on the host; un-sandboxed HTML/SVG uploads hijack every user’s session.', keyPoints: [{ heading: 'Persistent Server Shell', detail: 'Direct remote command execution inside the app runtime.' }, { heading: 'Storage Exhaustion DoS', detail: 'Missing byte limits let attackers fill disks or S3 quotas.' }], linkedActionId: 'remote-shell-exec' },
  { id: 'upload-prevention', stepNumber: 4, title: 'Prevention: Magic Bytes, Re-Encoding & Off-Origin Storage', subtitle: 'Defense-in-depth upload pipeline', summary: 'Inspect binary magic signatures, re-encode media, generate random UUID keys, and serve from an isolated CDN origin with `nosniff`.', keyPoints: [{ heading: 'Never Keep User Filenames', detail: 'Always generate server-controlled UUID filenames.' }, { heading: 'Isolate Origin & Execution', detail: 'Store uploads on object storage outside web roots with `Content-Disposition: attachment` for downloads.' }], linkedActionId: 'fix-magic-isolation' },
];

export const FILE_UPLOAD_CODE_COMPARISON: CodeComparisonBlock = {
  title: 'Avatar Upload Handler Security',
  language: 'typescript',
  vulnerableTitle: 'Vulnerable: Trusts Client MIME & Original Filename',
  vulnerableCode: `app.post('/api/avatar', upload.single('file'), async (req, res) => {
  // DANGEROUS: Client can forge mimetype and upload shell.php
  if (!req.file.mimetype.startsWith('image/')) return res.status(400).end();
  await fs.writeFile(\`public/uploads/\${req.file.originalname}\`, req.file.buffer);
  res.json({ url: \`/uploads/\${req.file.originalname}\` });
});`,
  fixedTitle: 'Fixed: Magic-Byte Verification + Image Re-Encode + UUID Storage',
  fixedCode: `app.post('/api/avatar', upload.single('file'), async (req, res) => {
  const sig = await fileTypeFromBuffer(req.file.buffer);
  if (!sig || !['image/png', 'image/jpeg'].includes(sig.mime)) {
    return res.status(415).json({ error: 'Unsupported media type' });
  }
  const cleanBuffer = await sharp(req.file.buffer).rotate().png().toBuffer();
  const safeKey = \`avatars/\${crypto.randomUUID()}.png\`;
  await isolatedObjectBucket.put(safeKey, cleanBuffer, { contentType: 'image/png' });
  res.json({ url: \`https://cdn.example-static.net/\${safeKey}\` });
});`,
};

export const FILE_UPLOAD_QUIZ: QuizQuestion[] = [
  {
    id: 'upl-q1',
    prompt: 'Why is checking `req.file.mimetype === "image/png"` insufficient validation?',
    options: [
      'Because browsers use uppercase MIME types',
      'Because `Content-Type` in multipart uploads is supplied directly by the client and easily forged',
      'Because PNG files do not have MIME types',
      'Because Express deletes headers on POST requests',
    ],
    correctIndex: 1,
    explanation: 'Attackers can attach any HTTP `Content-Type` header; servers must inspect actual binary magic signatures and re-encode images.',
  },
  {
    id: 'upl-q2',
    prompt: 'Why is serving user-uploaded `.html` or `.svg` files from a separate static domain (`cdn-usercontent.com`) important?',
    options: [
      'It isolates any embedded scripts from the main application’s Same-Origin Policy, cookies, and APIs',
      'It increases image resolution automatically',
      'It compresses files twice as fast',
      'It converts SVGs into SQL queries',
    ],
    correctIndex: 0,
    explanation: 'Off-origin hosting prevents scripts inside uploaded SVGs/HTML from accessing your main app’s cookies or origin APIs.',
  },
];
