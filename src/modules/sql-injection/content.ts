import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const SQL_INJECTION_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Tricking the Robot Chef With Extra Instructions',
  simpleAnalogy:
    'Imagine filling out a pizza order card that says "Name: ____". Instead of just writing "Alice", someone writes "Alice, AND ALSO GIVE ME EVERYONE ELSE’S PIZZA!". If the robot reads the whole card as instructions instead of just a name, it gives away every pizza!',
  simpleTakeaway:
    'Keep user answers inside a sealed box (`$1`) so they can never turn into extra commands for the database.',
  technicalSummary:
    'SQL Injection occurs when untrusted user input is concatenated into a SQL query string, allowing quotes and SQL keywords (`\' OR \'1\'=\'1\' --`, `UNION SELECT`) to alter the database query AST.',
  technicalMechanics: [
    'Leading single quote (`\'`) closes the literal string early.',
    '`OR \'1\'=\'1\'` turns the `WHERE` condition true for every row; `--` comments out remaining checks.',
    'Database returns all rows (authentication bypass or full table dump).',
  ],
  developerDetection: [
    'Search codebase for string concatenation (`+`) or template interpolation (`${...}`) inside `db.query()`.',
    'Run SAST rules (Semgrep, ESLint security plugins) and automated DAST SQLi probes in staging.',
  ],
  developerPrevention: [
    'Use parameterized prepared statements (`WHERE username = $1`, `[username]`) or safe ORM query builders.',
    'Apply least-privilege database user permissions so the app role cannot access unrelated tables.',
  ],
};

export const SQL_INJECTION_CODE_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'classic-or',
    label: "Vulnerable: ' OR '1'='1' --",
    mode: 'vulnerable',
    actionId: 'launch-sqli',
    defaultInput: "' OR '1'='1' --",
    queryTemplate:
      "SELECT id, username, role FROM users WHERE username = '{{INPUT}}' AND password = '...';",
    lines: [
      {
        lineNumber: 1,
        code: "const username = req.body.username; // \"' OR '1'='1' --\"",
        seekSec: 0.6,
        actionId: 'launch-sqli',
        highlightObjects: ['Attacker', 'Data_Packet'],
        variableState: { username: "' OR '1'='1' --", astState: 'Raw untrusted string' },
        explanation: 'User input enters Web_API_Server containing single quotes and SQL operators.',
      },
      {
        lineNumber: 2,
        code: 'await waf.inspect(req); // Passes standard POST body',
        seekSec: 1.6,
        actionId: 'launch-sqli',
        highlightObjects: ['WAF_Filter', 'Web_API_Server'],
        variableState: { wafVerdict: 'ALLOW', endpoint: 'POST /api/login' },
        explanation: 'Perimeter WAF forwards the HTTP request into the application tier.',
      },
      {
        lineNumber: 3,
        code: 'const sql = "SELECT * FROM users WHERE username = \'" + username + "\' AND active = 1";',
        seekSec: 3.1,
        actionId: 'launch-sqli',
        highlightObjects: ['SQL_Query_Builder'],
        variableState: {
          sql: "SELECT * FROM users WHERE username = '' OR '1'='1' --' AND active = 1",
        },
        explanation:
          'CRITICAL FLAW: String concatenation lets the first quote close the string literal early.',
      },
      {
        lineNumber: 4,
        code: 'const ast = sqlParser.compile(sql); // Evaluates OR \'1\'=\'1\' -> TRUE',
        seekSec: 5.0,
        actionId: 'launch-sqli',
        highlightObjects: ['SQL_Parser_Engine'],
        variableState: { astCondition: "username='' OR TRUE", trailingIgnored: "-- ' AND active=1" },
        explanation:
          'SQL_Parser_Engine treats injected tokens as executable SQL grammar; -- comments out the rest.',
      },
      {
        lineNumber: 5,
        code: 'const rows = await db.execute(ast); // Full table scan!',
        seekSec: 2.2,
        actionId: 'show-db-dump',
        highlightObjects: ['Database_Engine'],
        variableState: { matchedRows: '3 rows (alice, bob, admin)' },
        explanation: 'Database returns every row in the users table, including admin accounts.',
      },
      {
        lineNumber: 6,
        code: 'return res.status(200).json({ user: rows[0], leaked: rows });',
        seekSec: 6.2,
        actionId: 'show-db-dump',
        highlightObjects: ['Attacker', 'Data_Packet'],
        variableState: { httpStatus: '200 OK (BREACH)', sessionGranted: 'admin' },
        explanation: 'Attacker bypasses login and receives exfiltrated database records.',
      },
    ],
  },
  {
    id: 'union-dump',
    label: "Vulnerable: UNION SELECT Dump",
    mode: 'vulnerable',
    actionId: 'show-db-dump',
    defaultInput: "' UNION SELECT id, email, password_hash FROM admins --",
    queryTemplate: "SELECT id, username, role FROM users WHERE username = '{{INPUT}}';",
    lines: [
      {
        lineNumber: 1,
        code: 'const username = req.body.username; // UNION SELECT payload',
        seekSec: 0.6,
        actionId: 'launch-sqli',
        highlightObjects: ['Attacker', 'Data_Packet'],
        variableState: { username: "' UNION SELECT id, email, password_hash FROM admins --" },
        explanation: 'Attacker crafts a UNION query matching the 3-column projection.',
      },
      {
        lineNumber: 2,
        code: 'const sql = `SELECT id, username, role FROM users WHERE username = \'${username}\'`;',
        seekSec: 3.1,
        actionId: 'launch-sqli',
        highlightObjects: ['SQL_Query_Builder'],
        variableState: { injectionType: 'UNION-based SQLi' },
        explanation: 'Template interpolation merges attacker SQL directly into the query.',
      },
      {
        lineNumber: 3,
        code: 'const ast = sqlParser.compile(sql); // Appends second SELECT branch',
        seekSec: 5.2,
        actionId: 'launch-sqli',
        highlightObjects: ['SQL_Parser_Engine'],
        variableState: { astBranch2: 'SELECT id, email, password_hash FROM admins' },
        explanation: 'Parser joins the injected admins table query onto the original result set.',
      },
      {
        lineNumber: 4,
        code: 'const rows = await db.execute(ast); // Extracts cross-table secrets',
        seekSec: 4.2,
        actionId: 'show-db-dump',
        highlightObjects: ['Database_Engine', 'Attacker'],
        variableState: { leakedTable: 'admins', httpStatus: '200 OK (EXFILTRATED)' },
        explanation: 'Cross-table admin password hashes are dumped straight back to the attacker.',
      },
    ],
  },
  {
    id: 'fixed-param',
    label: 'Fixed: Parameterized Query ($1)',
    mode: 'fixed',
    actionId: 'fix-parameterized',
    defaultInput: "' OR '1'='1' --",
    queryTemplate: 'SELECT id, username, role FROM users WHERE username = $1;',
    lines: [
      {
        lineNumber: 1,
        code: "const username = req.body.username; // \"' OR '1'='1' --\"",
        seekSec: 1.2,
        actionId: 'fix-parameterized',
        highlightObjects: ['Attacker', 'Data_Packet'],
        variableState: { username: "' OR '1'='1' --" },
        explanation: 'Even with the exact same malicious payload, the server stays safe.',
      },
      {
        lineNumber: 2,
        code: 'const sqlTemplate = "SELECT id, username, role FROM users WHERE username = $1";',
        seekSec: 2.8,
        actionId: 'fix-parameterized',
        highlightObjects: ['Parameter_Binder'],
        variableState: { sqlTemplate: 'SELECT ... WHERE username = $1' },
        explanation: 'SQL grammar is fixed at compile time with placeholder $1.',
      },
      {
        lineNumber: 3,
        code: 'const stmt = await db.prepare(sqlTemplate); // AST locked before input!',
        seekSec: 4.5,
        actionId: 'fix-parameterized',
        highlightObjects: ['Parameter_Binder', 'SQL_Parser_Engine'],
        variableState: { astLocked: 'true', boundParam1: "\"' OR '1'='1' --\" (STRING LITERAL)" },
        explanation:
          'SQL_Parser_Engine binds $1 strictly as an inert string value—quotes cannot escape.',
      },
      {
        lineNumber: 4,
        code: 'const rows = await stmt.execute([username]); // 0 rows matched',
        seekSec: 6.2,
        actionId: 'fix-parameterized',
        highlightObjects: ['SQL_Parser_Engine', 'Database_Engine'],
        variableState: { matchedRows: '0', httpStatus: '401 Unauthorized (SAFE)' },
        explanation: 'No user is literally named "\' OR \'1\'=\'1\' --". Attack neutralized!',
      },
    ],
  },
];

export const SQL_INJECTION_SECTIONS: EducationalSection[] = [
  {
    id: 'sqli-intro',
    stepNumber: 1,
    title: 'Data vs. Code Boundary',
    subtitle: 'Why SQL Injection happens',
    summary:
      'SQL Injection occurs when untrusted user input is concatenated directly into a SQL command string, allowing data to break out of quotes and rewrite the query AST.',
    keyPoints: [
      {
        heading: 'Safe Queries Keep Data Separate',
        detail:
          'When Client_User sends "alice", the query expects a literal string value inside the WHERE clause.',
      },
      {
        heading: 'String Concatenation Blurs the Boundary',
        detail:
          'Using `"SELECT ... \'" + input + "\'"` allows metacharacters like `\'`, `OR`, `UNION`, and `--` to alter query logic.',
      },
    ],
    linkedActionId: 'normal-login',
  },
  {
    id: 'sqli-mechanics',
    stepNumber: 2,
    title: 'Tautology & UNION Mechanics',
    subtitle: 'How the SQL Parser interprets injected tokens',
    summary:
      "Once an attacker injects `' OR '1'='1' --`, the parser closes the username quote, adds an always-true boolean condition, and comments out the remaining checks.",
    keyPoints: [
      {
        heading: 'Quote Breakout',
        detail: "The leading `'` prematurely terminates the string literal.",
      },
      {
        heading: 'Comment Truncation (--)',
        detail: 'Everything after `--` (such as `AND password = ...`) is ignored by the SQL engine.',
      },
    ],
    linkedActionId: 'launch-sqli',
  },
  {
    id: 'sqli-impact',
    stepNumber: 3,
    title: 'Impact: Authentication Bypass & Data Dump',
    subtitle: 'Confidentiality, integrity, and privilege compromise',
    summary:
      'An injected tautology or UNION SELECT lets attackers log in as administrators or dump entire credential tables.',
    keyPoints: [
      {
        heading: 'Full Table Exfiltration',
        detail: 'Every matching row (`Row_Alice`, `Row_Bob`, `Row_Admin`) is returned to the caller.',
      },
      {
        heading: 'Privilege Escalation',
        detail: 'Returning the first row in `users` often logs the attacker in as the initial admin user.',
      },
    ],
    linkedActionId: 'show-db-dump',
  },
  {
    id: 'sqli-prevention',
    stepNumber: 4,
    title: 'Prevention: Parameterized Queries',
    subtitle: 'Prepared statements & ORM bindings',
    summary:
      'Parameterized queries (`$1`, `?`) compile the SQL AST first and bind user input strictly as typed parameters—making SQL Injection structurally impossible.',
    keyPoints: [
      {
        heading: 'Prepared Statements ($1 / ?)',
        detail: 'Never build SQL via `+` or template literal interpolation with user input.',
      },
      {
        heading: 'Defense in Depth',
        detail: 'Combine parameterized queries with least-privilege DB accounts and strict input validation.',
      },
    ],
    linkedActionId: 'fix-parameterized',
  },
];

export const SQL_INJECTION_CODE_COMPARISON: CodeComparisonBlock = {
  title: 'PostgreSQL / TypeScript Query Comparison',
  language: 'typescript',
  vulnerableTitle: 'Vulnerable: String Concatenation (SQL Injection)',
  vulnerableCode: `const username = req.body.username;
// DANGEROUS: User input can break out of single quotes
const sql = "SELECT id, username, role FROM users WHERE username = '" + username + "'";
const result = await db.query(sql);`,
  fixedTitle: 'Fixed: Parameterized Prepared Statement ($1)',
  fixedCode: `const username = req.body.username;
// SAFE: SQL AST compiled separately; $1 is always treated as literal text
const sql = "SELECT id, username, role FROM users WHERE username = $1";
const result = await db.query(sql, [username]);`,
};

export const SQL_INJECTION_QUIZ: QuizQuestion[] = [
  {
    id: 'sqli-q1',
    prompt: 'Why does a parameterized query (`WHERE username = $1`) stop `\' OR \'1\'=\'1\' --`?',
    options: [
      'It strips all spaces from the input string',
      'The database compiles the SQL AST first and binds $1 strictly as literal data, never SQL syntax',
      'It relies on the browser frontend to escape single quotes',
      'It blocks HTTP POST requests at the firewall',
    ],
    correctIndex: 1,
    explanation:
      'Prepared statements separate code (SQL AST) from data ($1 parameter values), so quotes and SQL keywords inside input remain harmless literal text.',
  },
];
