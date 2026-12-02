import type { ModuleActionSpec } from '../types';

export const RCE_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-safe-ping',
    label: 'Normal Host Ping',
    shortLabel: 'Normal',
    expectedClipName: 'Normal_Safe_Ping',
    description: 'Admin runs diagnostic ping on validated hostname `example.com`.',
    tone: 'cyan',
    sceneSectionId: 'rce-intro',
  },
  {
    id: 'shell-metachar-inject',
    label: 'Inject ; cat /etc/passwd',
    shortLabel: 'Inject ; cmd',
    expectedClipName: 'Shell_Metachar_Injection',
    description: 'Attacker appends `; cat /etc/passwd` into shell-interpolated `exec("ping -c 1 " + host)`.',
    tone: 'amber',
    sceneSectionId: 'rce-mechanics',
  },
  {
    id: 'arbitrary-cmd-exec',
    label: 'Execute Root Shell',
    shortLabel: 'Dump Shell',
    expectedClipName: 'Arbitrary_Command_Exec',
    description: '`/bin/sh -c` splits on `;` and executes attacker OS command on Host_Control_Core.',
    tone: 'red',
    sceneSectionId: 'rce-impact',
  },
  {
    id: 'fix-execfile-argv',
    label: 'Switch to execFile Argv',
    shortLabel: 'Fix (execFile)',
    expectedClipName: 'Parameterized_ExecFile_Fix',
    description: 'Replace `exec()` shell strings with `execFile("ping", ["-c", "1", host], { shell: false })`.',
    tone: 'emerald',
    sceneSectionId: 'rce-prevention',
  },
  {
    id: 'verify-rce-blocked',
    label: 'Verify Shell Blocked',
    shortLabel: 'Verify Safe',
    expectedClipName: 'Verified_RCE_Blocked',
    description: 'Input allowlist + `shell: false` prevents command chaining; metacharacters cannot invoke `/bin/sh`.',
    tone: 'blue',
    sceneSectionId: 'rce-prevention',
  },
];
