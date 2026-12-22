})();
__main.then((r) => {
  const verdict = {
    mode: MODE,
    calls: {
      phases: CALLS.phases.length,
      phaseNames: CALLS.phases,
      worldRun: CALLS.worldRun.length,
      worldRunCmds: CALLS.worldRun.map((x) => x.cmd),
      asks: CALLS.asks.length,
      askNames: CALLS.asks,
      reports: CALLS.reports.length,
      glob: CALLS.glob.length,
      artifactFile: CALLS.file.length
    },
    result: r
  };
  if (MODE === "success") {
    verdict.expect = "ok===true·phases===6·asks>=9(5实名+4候选)·worldRun===3(gate/therm/cert)·artifactFile===1";
    verdict.pass = !!(r && r.ok === true && CALLS.phases.length === 6 && CALLS.asks.length >= 9 && CALLS.worldRun.length === 3 && CALLS.file.length === 1);
  } else if (MODE === "fail-init") {
    verdict.expect = "ok===false·reason 含「init 契约闸未过」·asks===0（零席发动即断）";
    verdict.pass = !!(r && r.ok === false && String(r.reason || "").indexOf("init 契约闸未过") >= 0 && CALLS.asks.length === 0);
  } else {
    verdict.pass = false;
    verdict.expect = "unknown mode: " + MODE;
  }
  console.log("DRYRUN-VERDICT " + JSON.stringify(verdict));
  if (!verdict.pass) process.exit(4);
}).catch((e) => {
  console.log("DRYRUN-THROW " + String(e && e.stack ? e.stack : e).slice(0, 600));
  process.exit(3);
});
