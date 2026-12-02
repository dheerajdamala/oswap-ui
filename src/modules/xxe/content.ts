import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const XXE_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Sending a Blank Form That Tells the Clerk to Photocopy Secret Files',
  simpleAnalogy:
    'Imagine an invoice scanner where you can write "See attached folder #999 for my address." Instead of giving your address, you write "See the manager’s private diary"—and the scanner dutifully pastes the private diary onto the receipt!',
  simpleTakeaway:
    'Disable DTDs and External Entities in every XML parser—or use JSON instead of XML.',
  technicalSummary:
    'XML External Entity (XXE) injection exploits permissive XML parsers configured to process Document Type Definitions (`<!DOCTYPE>`) and external entity URIs (`SYSTEM "file://..."`, `http://...`).',
  technicalMechanics: [
    'XML payload defines `<!ENTITY xxe SYSTEM "file:///etc/passwd">` inside a DTD.',
    'Document body references `&xxe;` inside an echoed XML element.',
    'Parser resolves the external file/URL and embeds or exfiltrates its content.',
  ],
  developerDetection: [
    'Search codebase for `libxmljs`, Java `DocumentBuilderFactory`, Python `xml.etree`, PHP `simplexml_load_string`.',
    'Verify `disallow-doctype-decl`, `external-general-entities`, and `noent: false` parser flags.',
  ],
  developerPrevention: [
    'Disable DTD processing completely (`disallow-doctype-decl = true`) and external entities in parser settings.',
    'Migrate B2B/API integrations to JSON or use `defusedxml` (Python) / hardened parser presets.',
  ],
};

export const XXE_CODE_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'xxe-vuln',
    label: 'Vulnerable: Parser With Entities Enabled',
    mode: 'vulnerable',
    actionId: 'inject-dtd-xxe',
    defaultInput: '<?xml version="1.0"?><!DOCTYPE r [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><sku>&xxe;</sku>',
    queryTemplate: 'const doc = xmlParser.parse(req.body, { noent: true });',
    lines: [
      { lineNumber: 1, code: 'const xml = req.body; // Contains <!ENTITY xxe SYSTEM "file:///etc/passwd">', seekSec: 1.0, actionId: 'inject-dtd-xxe', highlightObjects: ['XXE_Attacker', 'XML_Order_Document'], variableState: { doctypePresent: 'true' }, explanation: 'XML payload embeds a SYSTEM file URI inside DOCTYPE.' },
      { lineNumber: 2, code: 'const doc = parseXml(xml, { noent: true }); // Resolves external DTD!', seekSec: 5.2, actionId: 'inject-dtd-xxe', highlightObjects: ['XML_Parser_Engine', 'DTD_Entity_Resolver'], variableState: { noent: 'true (UNSAFE)', targetUri: 'file:///etc/passwd' }, explanation: 'Parser treats SYSTEM entity as an instruction to read disk.' },
      { lineNumber: 3, code: 'return res.json({ sku: doc.get("sku").text() });', seekSec: 5.0, actionId: 'xxe-file-leak', highlightObjects: ['Local_System_Files', 'Exfiltrated_File_Chunk', 'XXE_Attacker'], variableState: { sku: 'root:x:0:0:root...' }, explanation: 'Local OS file content is returned inside parsed field.' },
    ],
  },
  {
    id: 'xxe-safe',
    label: 'Fixed: Disallow DOCTYPE & External Entities',
    mode: 'fixed',
    actionId: 'verify-xxe-safe',
    defaultInput: '<!DOCTYPE r [<!ENTITY xxe SYSTEM "file:///etc/passwd">]>',
    queryTemplate: 'defusedParser.parse(xml, { disallowDoctype: true, noent: false })',
    lines: [
      { lineNumber: 1, code: 'factory.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true);', seekSec: 3.5, actionId: 'fix-disable-dtd', highlightObjects: ['XML_Hardened_Shield'], variableState: { disallowDoctype: 'true', externalEntities: 'false' }, explanation: 'Hardened parser policy refuses all DTD declarations.' },
      { lineNumber: 2, code: 'if (xml.includes("<!DOCTYPE")) return res.status(400).send("DTD forbidden");', seekSec: 5.5, actionId: 'verify-xxe-safe', highlightObjects: ['XML_Hardened_Shield', 'XML_Order_Document'], variableState: { httpStatus: '400 Bad Request', diskRead: 'false' }, explanation: 'Attack payload is rejected immediately before filesystem access.' },
    ],
  },
];

export const XXE_SECTIONS: EducationalSection[] = [
  { id: 'xxe-intro', stepNumber: 1, title: 'XML DTDs & Entity Expansion', subtitle: 'Hidden features inside legacy XML parsers', summary: 'XML includes Document Type Definitions capable of defining macro entities pointing to external `file://` or `http://` resources.', keyPoints: [{ heading: 'Data Format That Executes I/O', detail: 'Unlike JSON, permissive XML parsers perform network/disk I/O while reading an input string.' }, { heading: 'Unexpected Attack Surface', detail: 'Even DOCX/SVG/RSS uploaders use XML parsers under the hood.' }], linkedActionId: 'normal-xml-parse' },
  { id: 'xxe-mechanics', stepNumber: 2, title: 'SYSTEM Entity Resolution', subtitle: 'Turning `<sku>&xxe;</sku>` into file disclosure', summary: 'When `noent` or external entities remain enabled, referencing `&xxe;` replaces the tag with local file contents.', keyPoints: [{ heading: 'In-Band XXE', detail: 'If the parsed tag is echoed back, `/etc/passwd` or `.env` leaks directly.' }, { heading: 'Blind / Out-of-Band XXE', detail: 'Even without echoing, parsers can exfiltrate data via external HTTP/DNS requests.' }], linkedActionId: 'inject-dtd-xxe' },
  { id: 'xxe-impact', stepNumber: 3, title: 'Impact: Local File Read, SSRF & Billion Laughs DoS', subtitle: 'Reading server files and pivoting internally', summary: 'XXE enables arbitrary local file disclosure, internal SSRF scans, and XML bomb Denial of Service.', keyPoints: [{ heading: 'Secrets & Config Theft', detail: 'Reads SSH keys, environment files, and source code.' }, { heading: 'Entity Expansion Bomb', detail: 'Nested recursive entities can exhaust gigabytes of RAM rapidly.' }], linkedActionId: 'xxe-file-leak' },
  { id: 'xxe-prevention', stepNumber: 4, title: 'Prevention: Disable DOCTYPE & Use Safe Formats', subtitle: 'Parser hardening checklist', summary: 'Disable DTD declarations completely (`disallow-doctype-decl`), upgrade XML libraries, or switch to JSON.', keyPoints: [{ heading: 'Turn Off DTDs Globally', detail: 'Configure every XML parser instance to reject `<!DOCTYPE>` and external entities.' }, { heading: 'Prefer JSON or Defused Parsers', detail: 'Use `defusedxml` or schema-validated JSON APIs.' }], linkedActionId: 'fix-disable-dtd' },
];

export const XXE_CODE_COMPARISON: CodeComparisonBlock = {
  title: 'XML Parser Security Configuration',
  language: 'typescript',
  vulnerableTitle: 'Vulnerable: Permissive Entity Expansion',
  vulnerableCode: `// DANGEROUS: Allows DOCTYPE external entity lookup
const doc = libxml.parseXml(req.body, {
  noent: true,
  dtdload: true,
});`,
  fixedTitle: 'Fixed: Reject DOCTYPE + Disable External Entities',
  fixedCode: `// SAFE: Strictly disables DTDs & external entity expansion
if (/<!(?:DOCTYPE|ENTITY)/i.test(req.body)) {
  throw new BadRequestError('XML DTD declarations are forbidden');
}
const doc = safeXmlParser.parse(req.body, { noent: false, dtdload: false });`,
};

export const XXE_QUIZ: QuizQuestion[] = [
  {
    id: 'xxe-q1',
    prompt: 'Which XML parser setting provides the strongest defense against XXE attacks?',
    options: [
      'Increasing parser timeout to 30 seconds',
      'Disabling DOCTYPE declarations and external entity resolution completely',
      'Requiring UTF-8 encoding',
      'Minifying whitespace before parsing',
    ],
    correctIndex: 1,
    explanation: 'Disabling DTDs (`disallow-doctype-decl`) and external entities cuts off both classic and blind XXE.',
  },
  {
    id: 'xxe-q2',
    prompt: 'Why can SVG image uploads still trigger XXE vulnerabilities?',
    options: [
      'SVGs are compressed ZIP files containing PNGs',
      'SVG is an XML-based format; unsafe SVG rasterizers can parse embedded DTD entities',
      'Browsers execute Java inside SVG files',
      'SVGs bypass TLS encryption',
    ],
    correctIndex: 1,
    explanation: 'Any XML-derived format (SVG, DOCX, XMPP, SOAP) invokes an XML parser that may resolve entities if unhardened.',
  },
];
