import type { VulnerabilityModuleConfig } from '../types';
import { XSS_ACTIONS } from './animationMapping';
import { XSS_CODE_COMPARISON, XSS_CODE_PRESETS, XSS_QUIZ, XSS_SECTIONS, XSS_THREE_LEVEL } from './content';
import { XSS_TIMELINE } from './timeline';

export const xssModule: VulnerabilityModuleConfig = {
  id: 'xss',
  owaspCode: 'XSS-11 · A05',
  title: 'Cross-Site Scripting (XSS)',
  tagline: 'Untrusted input executing as JavaScript inside a victim browser',
  description:
    'Trace stored and DOM-based XSS in 3D as malicious markup slips through raw HTML rendering, executes inside the victim’s origin, and gets neutralized by safe text sinks and strict CSP.',
  defaultGlbPath: '/models/xss.glb',
  expectedObjects: [
    { objectName: 'Commenter_User', displayName: 'Legitimate User', role: 'Normal Commenter', tier: 'Client', accent: 'cyan', relevance: 'Posts normal text comments.', securityNotes: ['Standard safe input baseline.'] },
    { objectName: 'Attacker_XSS', displayName: 'XSS Attacker', role: 'Payload Author', tier: 'Client', accent: 'red', relevance: 'Submits malicious script/event markup.', securityNotes: ['Targets raw innerHTML or template interpolation sinks.'] },
    { objectName: 'Web_Forum_Server', displayName: 'Web Forum Store', role: 'Application Server', tier: 'Application', accent: 'blue', relevance: 'Stores and serves user comments.', securityNotes: ['Must encode or sanitize contextually.'] },
    { objectName: 'DOM_Browser_Viewport', displayName: 'Victim Browser DOM', role: 'HTML/JS Runtime', tier: 'Access Gate', accent: 'amber', relevance: 'Renders comment HTML into DOM nodes.', securityNotes: ['Switch innerHTML to textContent or auto-escaped components.'] },
    { objectName: 'Victim_Session_Jar', displayName: 'Victim Session Cookie', role: 'Origin Auth State', tier: 'Data', accent: 'cyan', relevance: 'Holds active session cookie inside browser.', securityNotes: ['Protect auth cookies with HttpOnly + Secure + SameSite.'] },
    { objectName: 'Script_Sanitizer_Shield', displayName: 'Escaper & CSP Guard', role: 'Browser & Output Defense', tier: 'Identity & Policy', accent: 'emerald', relevance: 'Blocks inline execution and encodes markup.', securityNotes: ['Pair safe sinks with strict Content-Security-Policy.'] },
    { objectName: 'HTML_Comment_Post', displayName: 'Normal Comment Post', role: 'Safe Message Packet', tier: 'Transport', accent: 'cyan', relevance: 'Represents clean text comment.', securityNotes: [] },
    { objectName: 'Script_Injection_Payload', displayName: 'XSS Script Payload', role: 'Malicious Markup', tier: 'Transport', accent: 'amber', relevance: 'Carries `<script>` / `onerror` payload.', securityNotes: [] },
    { objectName: 'Stolen_Cookie_Exfil', displayName: 'Stolen Cookie Exfil', role: 'Leak Beacon', tier: 'Transport', accent: 'red', relevance: 'Exfiltrates cookie bytes to attacker origin.', securityNotes: [] },
  ],
  actions: XSS_ACTIONS,
  timelineEvents: XSS_TIMELINE,
  educationalSections: XSS_SECTIONS,
  threeLevelGuide: XSS_THREE_LEVEL,
  codeComparison: XSS_CODE_COMPARISON,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.6, 18.8], target: [0, 1.0, 0] },
    { id: 'dom-sink', label: 'Browser DOM Sink', position: [0, 6.2, 8.2], target: [0, 1.4, -2.5] },
    { id: 'cookie-jar', label: 'Victim Session Jar', position: [3.6, 5.4, 2.4], target: [0, 1.4, -5.8] },
  ],
  quiz: XSS_QUIZ,
  inSceneHotspots: [
    { id: 'hs-xss-norm', objectName: 'Commenter_User', offset: [0, 2.6, 0], label: 'Normal Post', tone: 'cyan', actionId: 'normal-comment' },
    { id: 'hs-xss-atk', objectName: 'Attacker_XSS', offset: [0, 2.6, 0], label: 'Inject XSS', tone: 'red', actionId: 'inject-stored-xss' },
    { id: 'hs-xss-dom', objectName: 'DOM_Browser_Viewport', offset: [0, 2.8, 0], label: 'Step Code', tone: 'amber', stepCode: true },
    { id: 'hs-xss-fix', objectName: 'Script_Sanitizer_Shield', offset: [0, 2.5, 0], label: 'Fix + CSP', tone: 'emerald', actionId: 'fix-escape-csp' },
  ],
  codeExecutionPresets: XSS_CODE_PRESETS,
};
