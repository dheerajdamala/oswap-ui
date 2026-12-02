import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const TOCTOU_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Two People Redeeming the Same Gift Card at Two Cash Registers at the Exact Same Second',
  simpleAnalogy:
    'If two cashiers both call the back office at 12:00:00.001 asking "Does card #42 still have \$100?", the office says "Yes!" to both before either cashier marks the card as spent—giving away \$200 on a \$100 card.',
  simpleTakeaway:
    'Check and update inside one atomic database operation (`UPDATE ... WHERE balance >= 100 RETURNING balance`) or row lock (`SELECT FOR UPDATE`), never in two separate read-then-write steps.',
  technicalSummary:
    'Time-of-Check to Time-of-Use (TOCTOU) race conditions occur when concurrent requests read shared state (Time of Check), pass validation simultaneously, and both mutate state (Time of Use) before locks or atomic constraints take effect.',
  technicalMechanics: [
    'App runs `const bal = await db.getBalance(id)` -> checks `if (bal >= 100)`.',
    'Attacker dispatches 10 parallel requests in a single TCP/HTTP2 packet burst so all pass `if (bal >= 100)` simultaneously.',
    'All 10 requests reach `await db.debit(id, 100)`, causing multi-spend / negative balance / duplicate coupon issue.',
  ],
  developerDetection: [
    'Look for read-check-then-write sequences outside `SERIALIZABLE` transactions or missing atomic `WHERE` guards.',
    'Run parallel race tests (Turbo Intruder / `Promise.all`) on balance transfers, coupon redeems, votes, and invite acceptance.',
  ],
  developerPrevention: [
    'Perform atomic conditional writes (`UPDATE wallets SET balance = balance - $1 WHERE id = $2 AND balance >= $1 RETURNING balance`).',
    'Use `SELECT ... FOR UPDATE` inside DB transactions plus database `UNIQUE` constraints and idempotency keys.',
  ],
};

export const TOCTOU_CODE_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'toc-vuln',
    label: 'Vulnerable: Read-Check-Then-Write Race Window',
    mode: 'vulnerable',
    actionId: 'concurrent-double-spend',
    defaultInput: '10 parallel POST /redeem',
    queryTemplate: 'SELECT balance -> if (balance >= 100) -> UPDATE balance = balance - 100',
    lines: [
      { lineNumber: 1, code: 'const { balance } = await db.query("SELECT balance FROM wallets WHERE id=$1", [id]);', seekSec: 1.5, actionId: 'concurrent-double-spend', highlightObjects: ['Race_Thread_A', 'Race_Thread_B', 'Balance_Check_Gate'], variableState: { threadA_bal: '$100', threadB_bal: '$100' }, explanation: 'TIME OF CHECK: Both concurrent threads read $100 simultaneously.' },
      { lineNumber: 2, code: 'if (balance < 100) return res.status(400).end(); // Both pass!', seekSec: 5.0, actionId: 'concurrent-double-spend', highlightObjects: ['Balance_Check_Gate', 'Vault_Debit_Engine'], variableState: { threadA_pass: 'true', threadB_pass: 'true' }, explanation: 'Neither thread has written yet, so both pass the balance guard.' },
      { lineNumber: 3, code: 'await db.query("UPDATE wallets SET balance = balance - 100 WHERE id=$1", [id]);', seekSec: 5.0, actionId: 'balance-overdraw-impact', highlightObjects: ['Vault_Debit_Engine', 'Coupon_Balance_Drawer'], variableState: { debitedTotal: '-$200 on $100 wallet!' }, explanation: 'TIME OF USE: Both write debits independently, overdrawing the ledger.' },
    ],
  },
  {
    id: 'toc-safe',
    label: 'Fixed: Atomic Single-Statement SQL Update',
    mode: 'fixed',
    actionId: 'verify-mutex-safe',
    defaultInput: '10 parallel POST /redeem',
    queryTemplate: 'UPDATE wallets SET balance = balance - 100 WHERE id = $1 AND balance >= 100 RETURNING balance;',
    lines: [
      { lineNumber: 1, code: 'const updated = await db.query("UPDATE wallets SET balance = balance - $1 WHERE id = $2 AND balance >= $1 RETURNING balance", [100, id]);', seekSec: 3.5, actionId: 'fix-atomic-lock', highlightObjects: ['Mutex_Tx_Lock', 'Coupon_Balance_Drawer'], variableState: { rowLockAcquired: 'Thread A first, Thread B queued' }, explanation: 'Database row lock fuses Time-of-Check and Time-of-Use into one atomic instruction.' },
      { lineNumber: 2, code: 'if (updated.rowCount === 0) return res.status(409).json({ error: "Insufficient balance / already redeemed" });', seekSec: 5.5, actionId: 'verify-mutex-safe', highlightObjects: ['Mutex_Tx_Lock', 'Race_Thread_B'], variableState: { threadA: '200 OK ($0 left)', threadB: '409 Conflict' }, explanation: 'Thread B sees balance=0 after lock release and fails safely.' },
    ],
  },
];

export const TOCTOU_SECTIONS: EducationalSection[] = [
  { id: 'toctou-intro', stepNumber: 1, title: 'The Check-vs-Use Gap', subtitle: 'Why sequential code breaks under concurrency', summary: 'In single-threaded dev tests, `read -> check -> update` passes cleanly. Under real concurrent requests, multiple threads interleave between read and write.', keyPoints: [{ heading: 'Time of Check', detail: 'Reading current balance/status (`SELECT balance`).' }, { heading: 'Time of Use', detail: 'Mutating state milliseconds later (`UPDATE balance`).' }], linkedActionId: 'single-valid-redeem' },
  { id: 'toctou-mechanics', stepNumber: 2, title: 'Single-Packet Race Attacks', subtitle: 'How attackers align requests to the microsecond', summary: 'HTTP/2 multiplexing lets attackers send 20 identical requests in one TCP packet so they hit your worker pool simultaneously.', keyPoints: [{ heading: 'Sub-Millisecond Arrival', detail: 'Eliminates network jitter, hitting database gaps reliably.' }, { heading: 'Async Await Gaps', detail: 'Any `await` between check and commit creates a wide TOCTOU race window.' }], linkedActionId: 'concurrent-double-spend' },
  { id: 'toctou-impact', stepNumber: 3, title: 'Impact: Double Spending & Limit Bypasses', subtitle: 'Free money, duplicate vouchers, rate-limit escapes', summary: 'Race conditions turn one-time coupons into unlimited credit, double-withdraw bank balances, or bypass MFA attempt counters.', keyPoints: [{ heading: 'Financial Double-Spend', detail: 'Withdrawing or transferring more than actual funds.' }, { heading: 'Coupon / Vote Abuse', detail: 'Redeeming single-use promo codes repeatedly.' }], linkedActionId: 'balance-overdraw-impact' },
  { id: 'toctou-prevention', stepNumber: 4, title: 'Prevention: Atomic Updates, Locks & Idempotency', subtitle: 'Closing the concurrency gap permanently', summary: 'Collapse check and update into one atomic SQL statement (`WHERE balance >= $1`), use `SELECT FOR UPDATE`, and enforce DB unique constraints.', keyPoints: [{ heading: 'Atomic Conditional Write', detail: '`UPDATE ... WHERE id=$1 AND balance >= $2 RETURNING *` eliminates read-then-write.' }, { heading: 'Unique Idempotency Keys', detail: 'Guarantees at-most-once execution across concurrent workers.' }], linkedActionId: 'fix-atomic-lock' },
];

export const TOCTOU_CODE_COMPARISON: CodeComparisonBlock = {
  title: 'Coupon / Wallet Redemption Concurrency Control',
  language: 'typescript',
  vulnerableTitle: 'Vulnerable: Non-Atomic Read-Check-Write (TOCTOU)',
  vulnerableCode: `app.post('/api/coupons/redeem', async (req, res) => {
  const wallet = await db.one('SELECT balance FROM wallets WHERE id = $1', [req.user.id]);
  if (wallet.balance < 100) return res.status(400).end();
  // RACE WINDOW: Concurrent requests both pass before UPDATE runs!
  await db.none('UPDATE wallets SET balance = balance - 100 WHERE id = $1', [req.user.id]);
  res.json({ ok: true });
});`,
  fixedTitle: 'Fixed: Atomic Conditional SQL Update (Row-Locked)',
  fixedCode: `app.post('/api/coupons/redeem', async (req, res) => {
  // SAFE: Database acquires exclusive row lock and evaluates check+debit atomically
  const row = await db.oneOrNone(
    'UPDATE wallets SET balance = balance - 100 WHERE id = $1 AND balance >= 100 RETURNING balance',
    [req.user.id],
  );
  if (!row) return res.status(409).json({ error: 'Insufficient balance' });
  res.json({ ok: true, balance: row.balance });
});`,
};

export const TOCTOU_QUIZ: QuizQuestion[] = [
  {
    id: 'toc-q1',
    prompt: 'Why does adding `UPDATE wallets SET balance = balance - 100 WHERE id = $1 AND balance >= 100` stop double-spending?',
    options: [
      'It pauses Node.js for 5 seconds between calls',
      'The database acquires a row lock and checks `balance >= 100` atomically inside the same write operation, so racing threads serialize cleanly',
      'It disables HTTPS keep-alive',
      'It runs only on the frontend browser',
    ],
    correctIndex: 1,
    explanation: 'Atomic conditional updates eliminate the gap between reading `balance` and decrementing it.',
  },
  {
    id: 'toc-q2',
    prompt: 'When could a balance check still suffer a TOCTOU flaw even inside a SQL transaction?',
    options: [
      'When using a plain `SELECT` without `FOR UPDATE` (in default `READ COMMITTED` isolation) before computing & writing a new balance in application code',
      'When column types are `INTEGER`',
      'When using prepared statements',
      'When queries return JSON',
    ],
    correctIndex: 0,
    explanation: 'Under `READ COMMITTED`, plain `SELECT` reads a snapshot without locking the row, allowing concurrent updates before `COMMIT`.',
  },
];
