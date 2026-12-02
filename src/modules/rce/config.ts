import type { VulnerabilityModuleConfig } from '../types';
import { RCE_ACTIONS } from './animationMapping';
import { RCE_CODE_COMPARISON, RCE_CODE_PRESETS, RCE_QUIZ, RCE_SECTIONS, RCE_THREE_LEVEL } from './content';
import { RCE_TIMELINE } from './timeline';

export const rceModule: VulnerabilityModuleConfig = {
  id: 'rce',
  owaspCode: 'RCE-18 · A05',
  title: 'OS Command Injection / RCE',
  tagline: 'Breaking out of shell strings with ; | $() to execute arbitrary binaries',
  description:
    'Watch `; cat /etc/passwd` split a diagnostic `ping` command inside `/bin/sh -c`, compromise the host core, and get eliminated cleanly with `execFile` parameterized `argv` arrays.',
  defaultGlbPath: '/models/rce.glb',
  expectedObjects: [
    { objectName: 'Admin_Ping_User', displayName: 'Legitimate Admin', role: 'Diagnostic Operator', tier: 'Client', accent: 'cyan', relevance: 'Submits safe hostname `example.com`.', securityNotes: [] },
    { objectName: 'RCE_Attacker', displayName: 'RCE Attacker', role: 'Shell Injector', tier: 'Client', accent: 'red', relevance: 'Appends `; cat /etc/passwd`.', securityNotes: [] },
    { objectName: 'Network_Tool_API', displayName: 'Ping Diagnostic API', role: 'HTTP Handler', tier: 'Application', accent: 'blue', relevance: 'Exposes `/api/diag/ping`.', securityNotes: [] },
    { objectName: 'Shell_Exec_Spawn', displayName: '/bin/sh -c Spawner', role: 'Unsafe Shell Wrapper', tier: 'Access Gate', accent: 'amber', relevance: 'Invokes POSIX shell parser.', securityNotes: [] },
    { objectName: 'Command_Argv_Guard', displayName: 'Argv + Allowlist Guard', role: 'Safe Subprocess Policy', tier: 'Identity & Policy', accent: 'emerald', relevance: 'Enforces `execFile` + `shell: false`.', securityNotes: [] },
    { objectName: 'OS_Command_Shell', displayName: 'OS Subprocess Shell', role: 'Command Interpreter', tier: 'Application', accent: 'red', relevance: 'Executes split OS commands.', securityNotes: [] },
    { objectName: 'Host_Control_Core', displayName: 'Root Host Core', role: 'Target Server OS', tier: 'Data', accent: 'red', relevance: 'Underlying OS files & runtime.', securityNotes: [] },
    { objectName: 'Command_Input_Packet', displayName: 'Host Input Packet', role: 'User Input Token', tier: 'Transport', accent: 'cyan', relevance: 'Carries hostname or `; cmd`.', securityNotes: [] },
    { objectName: 'Shell_Output_Dump', displayName: 'Exfiltrated Stdout', role: 'Shell Output Leak', tier: 'Transport', accent: 'red', relevance: 'Leaked command output.', securityNotes: [] },
  ],
  actions: RCE_ACTIONS,
  timelineEvents: RCE_TIMELINE,
  educationalSections: RCE_SECTIONS,
  threeLevelGuide: RCE_THREE_LEVEL,
  codeComparison: RCE_CODE_COMPARISON,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.6, 18.8], target: [0, 1.0, 0] },
    { id: 'shell', label: 'Shell Spawn & Guard', position: [0, 6.2, 8.2], target: [0, 1.4, -2.5] },
    { id: 'host', label: 'Host Control Core', position: [3.6, 5.4, 2.4], target: [0, 1.4, -5.8] },
  ],
  quiz: RCE_QUIZ,
  inSceneHotspots: [
    { id: 'hs-rce-norm', objectName: 'Admin_Ping_User', offset: [0, 2.6, 0], label: 'Safe Ping', tone: 'cyan', actionId: 'normal-safe-ping' },
    { id: 'hs-rce-atk', objectName: 'RCE_Attacker', offset: [0, 2.6, 0], label: 'Inject ; cmd', tone: 'red', actionId: 'shell-metachar-inject' },
    { id: 'hs-rce-shl', objectName: 'Shell_Exec_Spawn', offset: [0, 2.8, 0], label: 'Step Code', tone: 'amber', stepCode: true },
    { id: 'hs-rce-fix', objectName: 'Command_Argv_Guard', offset: [0, 2.5, 0], label: 'execFile Argv', tone: 'emerald', actionId: 'fix-execfile-argv' },
  ],
  codeExecutionPresets: RCE_CODE_PRESETS,
};
