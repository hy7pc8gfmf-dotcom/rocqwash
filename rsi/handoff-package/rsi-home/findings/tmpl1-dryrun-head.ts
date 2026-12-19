// tmpl1-dryrun-head.ts — §五 头尾件法·头件（tmpl1·SETCI-RSI-MINT-20261216）
// 桩形：facade 七件（phase/log/report/artifact/files/world/agent）全替假应答，零真实 spawn、零写盘、零网络。
// 模式经 argv 传：success=成功路径正控；fail-init=首闸失败路径负控。
const MODE = process.argv[2] || "success";
const CALLS = { phases: [], worldRun: [], asks: [], glob: [], board: [], file: [], reports: [], logs: [] };
function seatOut(extra) { return Object.assign({ ok: true, summary: "stub-ok（dryrun 桩应答·判定行=stub 成功路径）", blockers: [] }, extra || {}); }
const phase = (name) => { CALLS.phases.push(name); };
const log = (m) => { CALLS.logs.push(String(m)); };
const report = (row, board) => { CALLS.reports.push({ board: board, row: row }); };
const artifact = {
  board: (id, cfg) => { CALLS.board.push({ id: id }); },
  file: async (name, path, meta) => { CALLS.file.push({ name: name, path: path }); }
};
const files = {
  glob: async (pat) => {
    CALLS.glob.push(pat);
    return ["_setci-rsi-20261216/candidates/cand-a.json", "_setci-rsi-20261216/candidates/cand-b.json"];
  }
};
const world = {
  run: async (cmd, args) => {
    CALLS.worldRun.push({ cmd: cmd });
    if (MODE === "fail-init") return { exitCode: 1, stdout: "", stderr: "stub: gate red (pinYml False pinGate5 False)" };
    const joined = (args || []).join(" ");
    if (joined.indexOf("_THERMAL_LEVEL") >= 0) return { exitCode: 0, stdout: "thermal_age_s 5 level G2", stderr: "" };
    return { exitCode: 0, stdout: "pinYml True pinGate5 True E1control True head 4297fe2", stderr: "" };
  }
};
const agent = (name) => ({
  ask: async (askText) => {
    CALLS.asks.push(name);
    if (name === "doctor-baseline") return seatOut({ nStar: 2, noiseFloorPct: 3, tempLine: "98 (stub)" });
    if (String(name).indexOf("候选席-r") === 0) return seatOut({ candId: "cand-stub", wallMs: 1000, compiled: 10, keep: true });
    if (name === "oj-rsi") return seatOut({ admitted: 1, voided: 0, ledgerState: "admitted (stub)" });
    return seatOut();
  }
});
const __main = (async () => {
