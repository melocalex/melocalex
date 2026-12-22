<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner-light.svg" alt="Alexandre Melo — Head of AI and Forward Deployed Engineer. AI agents in production, payments, on-chain security. Florianópolis, shipping since 2008." width="100%">
</picture>

I put AI agents into production systems and make them earn their answers: tools for facts, evals for quality, and a paper trail when something breaks.

Head of AI and Forward Deployed Engineer at [BloomX](https://github.com/bloomx-tech), leading a team of 7. Our agents helped take card sales from zero to R$100k+/day ([how I use AI agents to ship payments code](https://www.linkedin.com/pulse/r100k-day-how-i-use-ai-agents-ship-payments-code-a-melo-u3r8f/)). Founder of [OpenSense](https://www.youtube.com/@opensensepw), a Web3 security community and Ethereum Foundation grantee. Open to FDE, AI engineer, and solutions or payments architect roles, remote or in Canada.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/numbers-dark.svg">
  <img src="assets/numbers-light.svg" alt="R$100k+ card sales per day, agent-built · 1,438 PR reviews by Iris' lineage · 6,120 games in an offline museum · 18 years shipping production code" width="100%">
</picture>

## Spotlight: Iris

A code reviewer where the model can't talk its way past the rules. Stage 0 checks the diff with plain Python, then Python decides which model findings count.

<a href="https://github.com/melocalex/iris#see-it-work"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/iris-demo-dark.svg"><img src="assets/iris-demo-light.svg" alt="Iris: the model proposes, Python decides. On a diff with verify=False, Stage 0 reports a blocker. If the model says LGTM, the verdict stays blocker. If it quotes a line the diff lacks, the finding becomes fix, unproven. If it quotes the added line exactly, the blocker stays. If it read half the diff but claims complete, the verdict is inconclusive." width="100%"></picture></a>

[See it work](https://github.com/melocalex/iris#see-it-work): seven real catches and a script you can run in a minute, no API key. [Iris](https://github.com/melocalex/iris) grew out of a private reviewer that covered 832 PRs across 36 repos. Python, runs over MCP or as a GitHub App.

**Her latest reviews**, straight from GitHub. Each line is what she found at that commit, not how the PR ended.

<!-- iris:reviews:start -->
- [melocalex#2](https://github.com/melocalex/melocalex/pull/2#pullrequestreview-6457732001) Show Iris's latest public reviews on the profile<br><sub>Dec 22, commit 8423a49 · 3 fixes, 1 suggestion, 1 before-merge check</sub>
- [iris#9](https://github.com/melocalex/iris/pull/9#pullrequestreview-6439415738) docs(readme): add a See it work section with real output<br><sub>Dec 21, commit c8deb9e · nothing to fix</sub>
- [iris#8](https://github.com/melocalex/iris/pull/8#pullrequestreview-6439165303) fix(preflight): stop failing open on indented or unparseable Python diff hunks<br><sub>Dec 21, commit b1d307f · 2 blockers, 2 fixes, 1 before-merge check · Unhandled ValueError and RecursionError crash Stage 0 preflight on malformed Python diffs</sub>
- [iris#7](https://github.com/melocalex/iris/pull/7#pullrequestreview-6438780869) docs: restructure AGENTS.md as a full repository guide<br><sub>Dec 21, commit 8850cfd · 1 blocker, 1 suggestion, 1 before-merge check · PR description references --no-verify (bypassed git/CI gate).</sub>
- [iris#6](https://github.com/melocalex/iris/pull/6#pullrequestreview-6438697899) docs: add AGENTS.md for coding agents working on the repo<br><sub>Dec 21, commit c9447b4 · nothing to fix</sub>
<!-- iris:reviews:end -->

## Featured work

<table>
<tr>
<td width="50%" valign="top">
<b><a href="https://github.com/melocalex/replay">Replay</a></b> · <a href="https://replay-policy-simulator.vercel.app">live demo</a><br>
Expense-policy simulator: replay 24 weeks of purchases before a new limit goes live.<br>
<sub>TypeScript · USD, BRL, MXN</sub>
</td>
<td width="50%" valign="top">
<b><a href="https://github.com/melocalex/music-store-ai-agent">Aria</a></b> · <a href="https://aria-music-store.streamlit.app/">demo</a> (sleeps when idle, one click wakes it)<br>
Portuguese music-store agent: PIX, freight, orders. Every price comes from a tool, never the model.<br>
<sub>Python · Pydantic AI, guardrails, evals</sub>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<b><a href="https://github.com/melocalex/lighteye">LightEye</a></b> · <a href="https://melocalex.github.io/lighteye/">live demo</a><br>
Ask what's on TV now. Answers cite the probe that backs them, or say "I don't know".<br>
<sub>TypeScript · 1,169 channels, EPG</sub>
</td>
<td width="50%" valign="top">
<b><a href="https://github.com/melocalex/comm-harness">Comm Harness</a></b><br>
Quiet pre-send check for Slack, Telegram and WhatsApp drafts. Silent when the draft is fine.<br>
<sub>Swift · macOS + Chrome, local-first, EN / PT-BR / ES</sub>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<b><a href="https://github.com/melocalex/ethSight">ethSight</a></b><br>
Read-only Ethereum forensics CLI: wallets, approvals, value flows. Never signs, no keys.<br>
<sub>TypeScript · LLM explain mode</sub>
</td>
<td width="50%" valign="top">
<b><a href="https://github.com/melocalex/Curator-OS">Curator OS</a></b><br>
A $30 MIPS handheld with 169 MB RAM becomes an offline, bilingual video-game museum.<br>
<sub>C99, Python · 6,120 games, EN / PT-BR</sub>
</td>
</tr>
</table>

## More from the workshop

**Agents and dev tools**

- [furniture-vision-search](https://github.com/melocalex/furniture-vision-search): photo in, ranked matches out, eval harness first
- [agent-knowledge-demo](https://github.com/melocalex/agent-knowledge-demo): AGENTS.md, skills and memory owned by CI
- [canopy](https://github.com/melocalex/canopy): agents don't say done, they prove it
- [applyos](https://github.com/melocalex/applyos): local-first job applications, you approve every fill

**On-chain, security and research**

- [FounderVillage](https://github.com/melocalex/FounderVillage): Solana protocol for a founder community, earn an asset's tokens and share its rent on-chain (Anchor, Token-2022)
- [prediction-bot-research](https://github.com/melocalex/prediction-bot-research): 31k rounds, walk-forward, honest verdict: no edge
- [OpenSense_sessions_exploits](https://github.com/melocalex/OpenSense_sessions_exploits): Foundry exploit PoCs
- [DamnVulnerableDefi-solutions](https://github.com/melocalex/DamnVulnerableDefi-solutions): solutions for each CTF challenge
- [mini-amm](https://github.com/melocalex/mini-amm): a ~100-line AMM for a UFSC lecture

**Teaching and play**

- [curso-adquirencia](https://github.com/melocalex/curso-adquirencia): card acquiring from first principles, PT-BR
- [the_stillness](https://github.com/melocalex/the_stillness): cozy survival horror for Roblox, Luau + Rojo

## Stack

TypeScript · Python · Node.js · Solidity · Rust · C · PostgreSQL · Redis · Kafka · OpenTelemetry · Ethereum · Solana · MCP

## Background

- **Security:** smart contract auditing (Foundry, Slither, Echidna, fuzzing, invariant testing), on-chain forensics, post-incident investigation. Designed and shipped Zokyo's CTF platform and bug bounty program.
- **Engineering:** backend systems for platforms serving millions of users (Catho, Endouble).
- **Leadership:** CTO at Avem (permissioned ledger for regulated environments), engineering lead at EDUXE.
- Polkadot Blockchain Academy, University of Cambridge, 2022.

## Find me

[X](https://x.com/melocalex) · [LinkedIn](https://www.linkedin.com/in/alexcmelo) · [OpenSense on YouTube](https://www.youtube.com/@opensensepw) · [Email](mailto:alexandre.carvalho.melo@gmail.com)
