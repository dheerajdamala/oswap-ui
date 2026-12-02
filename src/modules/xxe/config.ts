import type { VulnerabilityModuleConfig } from '../types';
import { XXE_ACTIONS } from './animationMapping';
import { XXE_CODE_COMPARISON, XXE_CODE_PRESETS, XXE_QUIZ, XXE_SECTIONS, XXE_THREE_LEVEL } from './content';
import { XXE_TIMELINE } from './timeline';

export const xxeModule: VulnerabilityModuleConfig = {
  id: 'xxe',
  owaspCode: 'XXE-14 · A05',
  title: 'XML External Entity (XXE)',
  tagline: 'Abusing DTD entity resolution to read local server files',
  description:
    'Inspect how permissive XML parsers expand `<!ENTITY ... SYSTEM "file:///etc/passwd">`, leak sensitive local host files, and get locked down by disabling DOCTYPE declarations.',
  defaultGlbPath: '/models/xxe.glb',
  expectedObjects: [
    { objectName: 'Partner_API_Client', displayName: 'Partner API Client', role: 'Normal XML Caller', tier: 'Client', accent: 'cyan', relevance: 'Sends clean XML order documents.', securityNotes: [] },
    { objectName: 'XXE_Attacker', displayName: 'XXE Attacker', role: 'DTD Payload Sender', tier: 'Client', accent: 'red', relevance: 'Embeds SYSTEM file URI entities in XML.', securityNotes: [] },
    { objectName: 'XML_Upload_Endpoint', displayName: 'XML Upload Endpoint', role: 'HTTP Receiver', tier: 'Application', accent: 'blue', relevance: 'Accepts `application/xml` POST bodies.', securityNotes: [] },
    { objectName: 'XML_Parser_Engine', displayName: 'XML Parser Engine', role: 'DOM / SAX Parser', tier: 'Access Gate', accent: 'amber', relevance: 'Expands entities unless hardened.', securityNotes: [] },
    { objectName: 'DTD_Entity_Resolver', displayName: 'DTD Entity Resolver', role: 'External URI Loader', tier: 'Application', accent: 'amber', relevance: 'Fetches `file://` or `http://` entity targets.', securityNotes: [] },
    { objectName: 'Local_System_Files', displayName: 'Host Disk (/etc/passwd)', role: 'OS Filesystem Target', tier: 'Data', accent: 'red', relevance: 'Sensitive local files readable by app process.', securityNotes: [] },
    { objectName: 'XML_Hardened_Shield', displayName: 'No-DTD Parser Shield', role: 'Hardened Defense', tier: 'Identity & Policy', accent: 'emerald', relevance: 'Disallows DOCTYPE & external entities.', securityNotes: [] },
    { objectName: 'XML_Order_Document', displayName: 'XML Document Packet', role: 'Inbound XML Payload', tier: 'Transport', accent: 'cyan', relevance: 'Carries order data or DTD payload.', securityNotes: [] },
    { objectName: 'Exfiltrated_File_Chunk', displayName: 'Leaked File Data', role: 'Disclosed Secret', tier: 'Transport', accent: 'red', relevance: 'Resolved OS file contents echoed back.', securityNotes: [] },
  ],
  actions: XXE_ACTIONS,
  timelineEvents: XXE_TIMELINE,
  educationalSections: XXE_SECTIONS,
  threeLevelGuide: XXE_THREE_LEVEL,
  codeComparison: XXE_CODE_COMPARISON,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.6, 18.8], target: [0, 1.0, 0] },
    { id: 'parser', label: 'Parser & DTD Engine', position: [0, 6.2, 8.2], target: [0, 1.4, -2.5] },
    { id: 'files', label: 'System Files', position: [3.6, 5.4, 2.4], target: [0, 1.4, -5.8] },
  ],
  quiz: XXE_QUIZ,
  inSceneHotspots: [
    { id: 'hs-xxe-norm', objectName: 'Partner_API_Client', offset: [0, 2.6, 0], label: 'Normal XML', tone: 'cyan', actionId: 'normal-xml-parse' },
    { id: 'hs-xxe-atk', objectName: 'XXE_Attacker', offset: [0, 2.6, 0], label: 'Inject DTD', tone: 'red', actionId: 'inject-dtd-xxe' },
    { id: 'hs-xxe-prs', objectName: 'XML_Parser_Engine', offset: [0, 2.8, 0], label: 'Step Code', tone: 'amber', stepCode: true },
    { id: 'hs-xxe-fix', objectName: 'XML_Hardened_Shield', offset: [0, 2.5, 0], label: 'Disable DTD', tone: 'emerald', actionId: 'fix-disable-dtd' },
  ],
  codeExecutionPresets: XXE_CODE_PRESETS,
};
