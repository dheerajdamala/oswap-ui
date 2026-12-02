import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const PATH_TRAVERSAL_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Using Back-Door Arrows (`../`) to Walk Out of the Visitor Lobby',
  simpleAnalogy:
    'If a museum storage robot accepts notes like "Go up 4 floors and open the director’s safe" instead of only picking boxes inside Shelf A, any visitor can trick the robot into bringing out private vault files.',
  simpleTakeaway:
    'Resolve the full real file path first and prove it stays strictly inside the allowed base folder (`resolved.startsWith(BASE_DIR + sep)`), or map opaque IDs instead of filenames.',
  technicalSummary:
    'Path Traversal (Directory Traversal) arises when user-supplied paths containing `../`, `..\\`, URL-encoded `%2e%2e%2f`, or symlinks break out of an intended base directory during file read/write operations.',
  technicalMechanics: [
    'Server concatenates or calls `path.join(BASE_DIR, req.query.file)`.',
    'Attacker passes `../../../../etc/passwd` (or encoded variants to slip past weak string filters).',
    'OS resolves parent-directory segments (`..`) and serves arbitrary system files or overwrites configs.',
  ],
  developerDetection: [
    'Audit `fs.readFile`, `res.sendFile`, `open()`, `zip.extractAllTo()` (Zip Slip) receiving filenames.',
    'Test naive `replace("../", "")` filters with `....//` or `%2e%2e%2f` double-encoding payloads.',
  ],
  developerPrevention: [
    'Use opaque UUID/database IDs rather than raw filenames from users.',
    'If paths are unavoidable, resolve canonical paths (`fs.realpathSync` / `path.resolve`) and check `target.startsWith(BASE_DIR + path.sep)`.',
  ],
};

export const PATH_TRAVERSAL_CODE_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'pt-vuln',
    label: 'Vulnerable: path.join(BASE, req.query.file)',
    mode: 'vulnerable',
    actionId: 'dot-dot-slash-escape',
    defaultInput: '../../../../etc/passwd',
    queryTemplate: 'const target = path.join("/var/app/uploads", req.query.file);',
    lines: [
      { lineNumber: 1, code: 'const file = String(req.query.file); // "../../../../etc/passwd"', seekSec: 1.0, actionId: 'dot-dot-slash-escape', highlightObjects: ['Traversal_Attacker', 'File_Path_Request'], variableState: { file: '../../../../etc/passwd' }, explanation: 'User controls filename parameter with parent traversal segments.' },
      { lineNumber: 2, code: 'const target = path.join("/var/app/uploads", file); // -> "/etc/passwd"', seekSec: 5.2, actionId: 'dot-dot-slash-escape', highlightObjects: ['Path_Resolver_Engine', 'OS_Secrets_Directory'], variableState: { target: '/etc/passwd', escapedBaseDir: 'true' }, explanation: 'path.join simplifies `..` and escapes /var/app/uploads.' },
      { lineNumber: 3, code: 'return res.sendFile(target); // Leaks system secrets!', seekSec: 5.0, actionId: 'system-file-exfil', highlightObjects: ['System_Password_File', 'Traversal_Attacker'], variableState: { httpStatus: '200 OK (BREACH)', fileRead: '/etc/passwd' }, explanation: 'Confidential host file is streamed in HTTP response.' },
    ],
  },
  {
    id: 'pt-safe',
    label: 'Fixed: Canonical Path Resolve + Trailing Sep Check',
    mode: 'fixed',
    actionId: 'verify-traversal-blocked',
    defaultInput: '../../../../etc/passwd',
    queryTemplate: 'if (!resolved.startsWith(BASE_DIR + path.sep)) return res.sendStatus(403);',
    lines: [
      { lineNumber: 1, code: 'const base = await fs.realpath("/var/app/uploads");', seekSec: 2.0, actionId: 'fix-canonical-jail', highlightObjects: ['Path_Canonicalizer_Jail'], variableState: { base: '/var/app/uploads' }, explanation: 'Canonicalize base directory first.' },
      { lineNumber: 2, code: 'const resolved = path.resolve(base, String(req.query.file));', seekSec: 3.5, actionId: 'verify-traversal-blocked', highlightObjects: ['Path_Canonicalizer_Jail', 'File_Path_Request'], variableState: { resolved: '/etc/passwd' }, explanation: 'Resolve target cleanly after URL decoding.' },
      { lineNumber: 3, code: 'if (!resolved.startsWith(base + path.sep)) return res.sendStatus(403);', seekSec: 5.5, actionId: 'verify-traversal-blocked', highlightObjects: ['Path_Canonicalizer_Jail', 'OS_Secrets_Directory'], variableState: { prefixMatch: 'false', httpStatus: '403 Forbidden' }, explanation: 'Strict trailing separator check blocks both `../` escapes and sibling prefix tricks like `/uploads-secret`.' },
    ],
  },
];

export const PATH_TRAVERSAL_SECTIONS: EducationalSection[] = [
  { id: 'pt-intro', stepNumber: 1, title: 'File Download Paths & Trust Boundaries', subtitle: 'Keeping file I/O jailed inside BASE_DIR', summary: 'Static download handlers map user parameters onto server filesystems where every `..` changes directory depth.', keyPoints: [{ heading: 'Why Naive Filters Fail', detail: '`file.replace("../", "")` fails against `....//` or `%2e%2e%2f`.' }, { heading: 'Trailing Separator Trap', detail: 'Checking `startsWith("/var/uploads")` without `+ path.sep` allows `/var/uploads-private`!' }], linkedActionId: 'normal-asset-fetch' },
  { id: 'pt-mechanics', stepNumber: 2, title: 'Dot-Dot-Slash & Zip Slip Escapes', subtitle: 'Climbing above the web root', summary: 'Both HTTP download endpoints and ZIP archive extractors can climb out of target folders via `../`.', keyPoints: [{ heading: 'OS Resolution', detail: '`path.join` collapses `../` silently—always check the resolved absolute path afterward.' }, { heading: 'Symlink Escapes', detail: 'Use `fs.realpath` to resolve symlinks before checking the base directory prefix.' }], linkedActionId: 'dot-dot-slash-escape' },
  { id: 'pt-impact', stepNumber: 3, title: 'Impact: Config Disclosure & Arbitrary Write', subtitle: 'From source theft to RCE', summary: 'Reading leaks `.env`, SSH keys, and app source; writing overwrites authorized_keys or app code.', keyPoints: [{ heading: 'Credential Theft', detail: 'Exposes database passwords and signing keys.' }, { heading: 'Arbitrary Overwrite', detail: 'Path traversal in file uploads or ZIP unpackers leads directly to RCE.' }], linkedActionId: 'system-file-exfil' },
  { id: 'pt-prevention', stepNumber: 4, title: 'Prevention: Opaque IDs & Canonical Root Jails', subtitle: 'Two rock-solid patterns', summary: 'Prefer database file IDs over user filenames, and always validate canonical resolved paths with `base + path.sep`.', keyPoints: [{ heading: 'ID-Mapped Lookup', detail: 'Map UUID -> DB metadata -> internal path without touching user path strings.' }, { heading: 'Canonical Prefix Check', detail: 'Resolve realpath after all normalization and verify `resolved.startsWith(base + path.sep)`.' }], linkedActionId: 'fix-canonical-jail' },
];

export const PATH_TRAVERSAL_CODE_COMPARISON: CodeComparisonBlock = {
  title: 'Safe Static File Download Endpoint',
  language: 'typescript',
  vulnerableTitle: 'Vulnerable: Unchecked path.join()',
  vulnerableCode: `app.get('/download', (req, res) => {
  // DANGEROUS: "../../../../etc/passwd" escapes BASE_DIR
  const fullPath = path.join(BASE_DIR, String(req.query.file || ''));
  res.sendFile(fullPath);
});`,
  fixedTitle: 'Fixed: Canonical Realpath + Base Directory Jail',
  fixedCode: `app.get('/download', async (req, res) => {
  const realBase = await fs.realpath(BASE_DIR);
  const candidate = path.resolve(realBase, String(req.query.file || ''));
  if (!candidate.startsWith(realBase + path.sep)) {
    return res.status(403).send('Forbidden');
  }
  const realTarget = await fs.realpath(candidate);
  if (!realTarget.startsWith(realBase + path.sep)) return res.status(403).end();
  res.sendFile(realTarget);
});`,
};

export const PATH_TRAVERSAL_QUIZ: QuizQuestion[] = [
  {
    id: 'pt-q1',
    prompt: 'Why should a root jail check `resolved.startsWith(baseDir + path.sep)` instead of `resolved.startsWith(baseDir)`?',
    options: [
      'Without the trailing separator, a sibling directory like `/app/uploads-secret/key.txt` falsely matches `/app/uploads`',
      'Windows rejects paths without trailing slashes',
      'Node.js `startsWith` is case-insensitive otherwise',
      'It speeds up disk reads by 10x',
    ],
    correctIndex: 0,
    explanation: 'A sibling directory sharing the prefix (`/var/uploads_admin`) passes a bare prefix check unless terminated by `path.sep`.',
  },
  {
    id: 'pt-q2',
    prompt: 'Why is `input.replace("../", "")` considered broken protection against Path Traversal?',
    options: [
      'It fails on non-recursive bypasses like `....//` (which becomes `../` after one pass) and URL/Unicode encodings',
      'String replace mutates `req` headers',
      'It removes file extensions like `.pdf`',
      'It breaks HTTPS certificates',
    ],
    correctIndex: 0,
    explanation: 'Blacklisting substrings is fragile; canonical resolution + prefix assertion validates the final OS target.',
  },
];
