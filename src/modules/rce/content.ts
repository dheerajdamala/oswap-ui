import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const RCE_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Squeezing a Extra Command After a Semicolon in a Walkie-Talkie Message',
  simpleAnalogy:
    'Imagine telling a warehouse robot `"Check aisle A1"`. If an attacker shouts `"A1; AND ALSO OPEN THE MAIN SAFE"`, and the robot splits instructions at `;`, it obeys the second command without questioning it!',
  simpleTakeaway:
    'Never invoke a shell (`exec` / `shell=True`) with user input—validate inputs strictly and pass argument arrays directly (`execFile(cmd, [args])`).',
  technicalSummary:
    'OS Command Injection / Remote Code Execution occurs when untrusted input is interpolated into shell command strings executed via `/bin/sh -c` or `cmd.exe /c`, allowing metacharacters (`;`, `&&`, `|`, `` `...` ``, `$()`) to execute arbitrary binaries.',
  technicalMechanics: [
    'App runs `child_process.exec("ping -c 1 " + host)` or Python `subprocess.run(cmd, shell=True)`.',
    'Metacharacters like `;`, `&&`, or `$(...)` terminate `ping` and launch attacker commands inside the container/host.',
    'Attacker gains shell access, reads secrets, or establishes a reverse shell.',
  ],
  developerDetection: [
    'Flag all `exec()`, `execSync()`, `eval()`, `Function()`, `shell: true`, and Python `os.system()` calls.',
    'Prefer native language libraries (`dns.lookup`, HTTP health checks) instead of shelling out to CLI utilities.',
  ],
  developerPrevention: [
    'Use parameterized argument arrays (`execFile(bin, [arg1, arg2], { shell: false })`) so OS spawns the binary directly without `/bin/sh`.',
    'Validate inputs against strict allowlists (`^[a-zA-Z0-9.-]+$`) and run containers non-root with read-only filesystems.',
  ],
};

export const RCE_CODE_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'rce-vuln',
    label: 'Vulnerable: child_process.exec() Shell String',
    mode: 'vulnerable',
    actionId: 'shell-metachar-inject',
    defaultInput: '1.1.1.1; cat /etc/passwd',
    queryTemplate: 'exec(`ping -c 1 ${req.body.host}`);',
    lines: [
      { lineNumber: 1, code: 'const host = req.body.host; // "1.1.1.1; cat /etc/passwd"', seekSec: 1.0, actionId: 'shell-metachar-inject', highlightObjects: ['RCE_Attacker', 'Command_Input_Packet'], variableState: { host: '1.1.1.1; cat /etc/passwd' }, explanation: 'User input includes semicolon command separator.' },
      { lineNumber: 2, code: 'exec(`ping -c 1 ${host}`, cb); // Spawns /bin/sh -c "..."', seekSec: 5.2, actionId: 'shell-metachar-inject', highlightObjects: ['Shell_Exec_Spawn', 'OS_Command_Shell'], variableState: { shellCmd: '/bin/sh -c ping -c 1 1.1.1.1; cat /etc/passwd' }, explanation: 'Shell interprets `;` as end of first command and executes `cat /etc/passwd`.' },
      { lineNumber: 3, code: 'return res.send(stdout); // Streams root OS files!', seekSec: 5.0, actionId: 'arbitrary-cmd-exec', highlightObjects: ['Host_Control_Core', 'Shell_Output_Dump', 'RCE_Attacker'], variableState: { stdout: 'root:x:0:0:root...', compromised: 'FULL RCE' }, explanation: 'Arbitrary OS output returned directly to attacker.' },
    ],
  },
  {
    id: 'rce-safe',
    label: 'Fixed: Allowlist + execFile (shell: false)',
    mode: 'fixed',
    actionId: 'verify-rce-blocked',
    defaultInput: '1.1.1.1; cat /etc/passwd',
    queryTemplate: 'execFile("ping", ["-c", "1", validatedHost], { shell: false })',
    lines: [
      { lineNumber: 1, code: 'if (!/^[a-zA-Z0-9.-]{1,253}$/.test(host)) return res.sendStatus(400);', seekSec: 3.5, actionId: 'fix-execfile-argv', highlightObjects: ['Command_Argv_Guard'], variableState: { regexPassed: 'false', rejectedChars: '; / space' }, explanation: 'Strict allowlist rejects shell metacharacters immediately.' },
      { lineNumber: 2, code: 'execFile("ping", ["-c", "1", host], { shell: false }, cb);', seekSec: 5.5, actionId: 'verify-rce-blocked', highlightObjects: ['Command_Argv_Guard', 'Host_Control_Core'], variableState: { shell: 'false', httpStatus: '400 Blocked' }, explanation: 'Even without regex, `execFile` passes `argv` directly to `execve()` without `/bin/sh` parsing.' },
    ],
  },
];

export const RCE_SECTIONS: EducationalSection[] = [
  { id: 'rce-intro', stepNumber: 1, title: 'Why Spawning Shells Is Dangerous', subtitle: 'exec() vs execFile()', summary: 'Shell wrappers (`/bin/sh -c`) interpret punctuation (`;`, `|`, `&&`, `$()`) as instructions instead of argument text.', keyPoints: [{ heading: 'Prefer Native APIs', detail: 'Use `net.connect` or `dns.lookup` instead of shelling out to `ping`/`curl`.' }, { heading: 'Avoid shell: true', detail: 'Spawning `/bin/sh` exposes the full shell grammar to untrusted strings.' }], linkedActionId: 'normal-safe-ping' },
  { id: 'rce-mechanics', stepNumber: 2, title: 'Command Chaining & Subshells', subtitle: 'How `;`, `|`, and `$()` hijack execution', summary: 'One unquoted variable inside a shell command lets attackers chain arbitrary binaries or reverse shells.', keyPoints: [{ heading: 'Separators (; && ||)', detail: 'Run a second command regardless of or dependent on the first exit code.' }, { heading: 'Subshell Substitution ($(cmd))', detail: 'Executes commands even inside double quotes!' }], linkedActionId: 'shell-metachar-inject' },
  { id: 'rce-impact', stepNumber: 3, title: 'Impact: Total Host Takeover', subtitle: 'Severity 10.0 Critical', summary: 'With RCE, attackers can steal keys, pivot across internal networks, deploy cryptominers, or wipe data.', keyPoints: [{ heading: 'Full Data & Key Compromise', detail: 'Reads memory, env vars, certs, and mounted secrets.' }, { heading: 'Persistent Backdoors', detail: 'Installs reverse shells inside compromised workloads.' }], linkedActionId: 'arbitrary-cmd-exec' },
  { id: 'rce-prevention', stepNumber: 4, title: 'Prevention: Native APIs, execFile & Strict Allowlists', subtitle: 'Eliminate shell parsing completely', summary: 'Use native SDK calls; when a subprocess is truly required, pass `argv` arrays with `shell: false` plus strict input allowlists.', keyPoints: [{ heading: 'Parameterized Argv Arrays', detail: '`execFile(bin, [arg], { shell: false })` guarantees arguments stay literal.' }, { heading: 'Least-Privilege Runtime', detail: 'Run non-root with dropped Linux capabilities and read-only rootfs.' }], linkedActionId: 'fix-execfile-argv' },
];

export const RCE_CODE_COMPARISON: CodeComparisonBlock = {
  title: 'Subprocess Execution Comparison',
  language: 'typescript',
  vulnerableTitle: 'Vulnerable: String-Interpolated exec() Shell Call',
  vulnerableCode: `import { exec } from 'node:child_process';
app.post('/api/diag/ping', (req, res) => {
  // DANGEROUS: /bin/sh parses ';', '|', '&&', and '$()'
  exec(\`ping -c 1 \${req.body.host}\`, (err, stdout) => res.send(stdout));
});`,
  fixedTitle: 'Fixed: Strict Allowlist + execFile Argv Array',
  fixedCode: `import { execFile } from 'node:child_process';
app.post('/api/diag/ping', (req, res) => {
  const host = String(req.body.host ?? '');
  if (!/^[a-zA-Z0-9.-]{1,253}$/.test(host)) return res.status(400).send('Invalid host');
  // SAFE: Direct execve() call with shell:false; no shell interpretation
  execFile('ping', ['-c', '1', host], { shell: false }, (_e, out) => res.send(out));
});`,
};

export const RCE_QUIZ: QuizQuestion[] = [
  {
    id: 'rce-q1',
    prompt: 'Why is `execFile("ping", ["-c", "1", host], { shell: false })` much safer than `exec("ping -c 1 " + host)`?',
    options: [
      'It runs `ping` inside the user’s browser',
      'With `shell: false`, the OS passes `host` directly as a single argv entry to `ping` without invoking `/bin/sh` to interpret `;` or `$()`',
      'It automatically encrypts stdout with AES',
      'It blocks IPv4 packets',
    ],
    correctIndex: 1,
    explanation: 'Bypassing the shell means metacharacters in `host` are never split into separate OS commands.',
  },
  {
    id: 'rce-q2',
    prompt: 'Even inside double quotes like `exec("echo \\"" + input + "\\"")`, why can attackers still execute commands in bash?',
    options: [
      'Bash evaluates command substitutions like `$(whoami)` and backticks `` `whoami` `` inside double-quoted strings',
      'Echo runs as kernel mode',
      'Spaces break bash parsing inside quotes',
      'Node.js strips double quotes automatically',
    ],
    correctIndex: 0,
    explanation: 'Double quotes do not prevent `$()` or backtick execution in POSIX shells.',
  },
];
