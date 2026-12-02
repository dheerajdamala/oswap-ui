import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const SSTI_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Letting Guests Rewrite the Mail-Merge Formula Instead of Just Typing Their Name',
  simpleAnalogy:
    'In a mail merge letter `"Hello {{name}}"`, typing `Alice` is safe. But if a programmer glues your input directly into the master formula before running the printer, typing `{{7*7}}` makes the printer execute math and even read private desk drawers!',
  simpleTakeaway:
    'Never build template strings from user input—pass user input strictly as variables (`render("Hello {{name}}", { name })`).',
  technicalSummary:
    'Server-Side Template Injection (SSTI) occurs when user input is concatenated directly into a server template string (Jinja2, Pug, EJS, Handlebars, Nunjucks) before compilation, allowing expression evaluation and server-side RCE.',
  technicalMechanics: [
    'Code constructs template source dynamically: ``nunjucks.renderString(`Hello ${req.query.name}`)``.',
    'Polyglot probe `{{7*7}}` or `${7*7}` evaluates to `49`, proving code evaluation on the backend.',
    'Attackers traverse object prototypes (`__class__`, `constructor`, `process.mainModule`) to achieve full RCE.',
  ],
  developerDetection: [
    'Search for `renderString`, `jinja2.Template(userInput)`, `ejs.render(userStr)`, or `Mustache.render` receiving concatenated strings.',
    'Probe reflection points with harmless template markers like `{{7*7}}` / `${7*7}` in staging.',
  ],
  developerPrevention: [
    'Always compile static template files/strings and pass user input solely inside the context dictionary (`render("greet.njk", { name })`).',
    'If end-users truly must author templates, use a strictly logic-less engine (Mustache) or isolated sandbox without runtime globals.',
  ],
};

export const SSTI_CODE_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'ssti-vuln',
    label: 'Vulnerable: renderString(`Hello ${input}`)',
    mode: 'vulnerable',
    actionId: 'inject-ssti-expr',
    defaultInput: '{{7*7}}',
    queryTemplate: 'nunjucks.renderString(`Hello ${req.query.name}`);',
    lines: [
      { lineNumber: 1, code: 'const tpl = `<h1>Hello ${req.query.name}</h1>`; // Attacker controls template source!', seekSec: 1.0, actionId: 'inject-ssti-expr', highlightObjects: ['SSTI_Attacker', 'Web_Template_Router'], variableState: { tpl: '<h1>Hello {{7*7}}</h1>' }, explanation: 'User string becomes raw template code instead of a context variable.' },
      { lineNumber: 2, code: 'const html = nunjucks.renderString(tpl); // Evaluates 7*7 -> 49!', seekSec: 5.2, actionId: 'inject-ssti-expr', highlightObjects: ['Template_Render_Engine', 'Code_Eval_Sandbox'], variableState: { evaluated: '<h1>Hello 49</h1>' }, explanation: 'Template engine compiles and executes injected expressions.' },
      { lineNumber: 3, code: '// Prototype chain escape -> dumps process.env secrets!', seekSec: 5.0, actionId: 'ssti-secrets-leak', highlightObjects: ['Server_Env_Runtime', 'Extracted_Secret_Env', 'SSTI_Attacker'], variableState: { leaked: 'DB_URL + JWT_SECRET' }, explanation: 'Arbitrary server expression reads environment variables and spawns RCE.' },
    ],
  },
  {
    id: 'ssti-safe',
    label: 'Fixed: Static Template + Context Object',
    mode: 'fixed',
    actionId: 'verify-literal-output',
    defaultInput: '{{7*7}}',
    queryTemplate: 'nunjucks.renderString("<h1>Hello {{ name }}</h1>", { name: req.query.name });',
    lines: [
      { lineNumber: 1, code: 'const STATIC_TPL = "<h1>Hello {{ name }}</h1>"; // Fixed template source', seekSec: 3.5, actionId: 'fix-sandboxed-template', highlightObjects: ['Strict_AutoEscape_Shield', 'Template_Render_Engine'], variableState: { templateSource: 'STATIC / IMMUTABLE' }, explanation: 'Template delimiters are controlled strictly by developer code.' },
      { lineNumber: 2, code: 'return nunjucks.renderString(STATIC_TPL, { name: req.query.name });', seekSec: 5.5, actionId: 'verify-literal-output', highlightObjects: ['Strict_AutoEscape_Shield', 'User_Template_Input'], variableState: { output: '<h1>Hello {{7*7}}</h1>', evaluated: 'false' }, explanation: 'Input is passed as inert string data and HTML-escaped on output.' },
    ],
  },
];

export const SSTI_SECTIONS: EducationalSection[] = [
  { id: 'ssti-intro', stepNumber: 1, title: 'Template Source vs. Template Data', subtitle: 'The single boundary that prevents SSTI', summary: 'Template engines are safe when developers write the template and users supply only key/value data.', keyPoints: [{ heading: 'Data Binding Only', detail: 'Pass `{ name: userInput }` into `render("hello.njk", data)`.' }, { heading: 'String Interpolation Danger', detail: 'Concatenating user strings into `renderString()` turns user text into server code.' }], linkedActionId: 'normal-template-render' },
  { id: 'ssti-mechanics', stepNumber: 2, title: 'Expression Evaluation & Sandbox Escape', subtitle: 'From `{{7*7}}` probe to `process.env`', summary: 'Once delimiters parse, attackers walk class/prototype hierarchies (`constructor`, `__subclasses__()`) to execute arbitrary server code.', keyPoints: [{ heading: 'Arithmetic Probe', detail: 'If `{{7*7}}` renders as `49`, the app is compiling user input as template expressions.' }, { heading: 'Prototype / Introspection Gadgets', detail: 'Full-featured template engines give access to host runtime objects unless strictly isolated.' }], linkedActionId: 'inject-ssti-expr' },
  { id: 'ssti-impact', stepNumber: 3, title: 'Impact: Environment Leaks & Full RCE', subtitle: 'Complete server compromise', summary: 'SSTI commonly escalates immediately to reading secrets (`process.env`) and executing OS shell commands.', keyPoints: [{ heading: 'Secret Extraction', detail: 'Reads cloud keys, signing secrets, and database URIs.' }, { heading: 'Remote Code Execution', detail: 'Allows attackers to run arbitrary shell binaries on the backend host.' }], linkedActionId: 'ssti-secrets-leak' },
  { id: 'ssti-prevention', stepNumber: 4, title: 'Prevention: Static Templates & Logic-Less Sandboxes', subtitle: 'Zero-evaluation guarantees', summary: 'Always pre-compile fixed templates and treat user fields exclusively as bound data variables.', keyPoints: [{ heading: 'Never Interpolate Source', detail: 'Treat template strings like SQL queries—never build them via concatenation.' }, { heading: 'Logic-Less Templates for Customization', detail: 'For user-editable themes, enforce logic-less syntax (Mustache) with auto-escaping enabled.' }], linkedActionId: 'fix-sandboxed-template' },
];

export const SSTI_CODE_COMPARISON: CodeComparisonBlock = {
  title: 'Template Engine Invocation Comparison',
  language: 'typescript',
  vulnerableTitle: 'Vulnerable: User Input Inside Template Source',
  vulnerableCode: `app.get('/greet', (req, res) => {
  // DANGEROUS: User string concatenated into Nunjucks template source
  const html = nunjucks.renderString(\`Hello \${req.query.name}\`);
  res.send(html);
});`,
  fixedTitle: 'Fixed: Immutable Template + Bound Context Variable',
  fixedCode: `app.get('/greet', (req, res) => {
  // SAFE: Input passed as variable; delimiters inside input are never parsed
  const html = nunjucks.renderString('Hello {{ name }}', {
    name: String(req.query.name ?? 'Guest'),
  });
  res.send(html);
});`,
};

export const SSTI_QUIZ: QuizQuestion[] = [
  {
    id: 'ssti-q1',
    prompt: 'What causes Server-Side Template Injection (SSTI)?',
    options: [
      'Passing too many CSS classes to an HTML element',
      'Concatenating or interpolating untrusted user input directly into template source code before compiling/rendering',
      'Using JSX inside React components',
      'Enabling gzip compression',
    ],
    correctIndex: 1,
    explanation: 'SSTI arises when user input becomes part of the template syntax itself instead of being passed as a context data value.',
  },
  {
    id: 'ssti-q2',
    prompt: 'When testing safely, what response proves an endpoint is vulnerable to SSTI after submitting `{{7*7}}`?',
    options: [
      'The page prints literal `"{{7*7}}"`',
      'The server evaluates the expression and renders `"49"`',
      'The browser changes font color',
      'A 404 image icon appears',
    ],
    correctIndex: 1,
    explanation: 'Receiving `49` confirms the backend template compiler evaluated `7*7` as code.',
  },
];
