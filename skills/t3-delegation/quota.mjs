import { homedir } from "node:os";
import { join } from "node:path";
import { statSync } from "node:fs";

// T3 normally refreshes every five minutes. Allow one missed update.
const maxAge = 10 * 60_000;
const members = [
  { id: "antigravity", model: "gemini-helium", windows: ["gemini-5h", "gemini-weekly"] },
  { id: "codex", model: "gpt-6.2-sol", windows: ["primary", "secondary"] },
];

function assess(member, limits, now) {
  const age = now - Date.parse(limits?.checkedAt);
  if (!Array.isArray(limits?.windows) || limits.unavailable || limits.needsUsageAccess ||
      !Number.isFinite(age) || age < 0 || age > maxAge) {
    return { status: "unknown" };
  }

  const remaining = {};
  let blockedUntil = 0;
  for (const window of limits.windows) {
    if (!member.windows.includes(window.id) || window.providerIds ||
        (window.modelIds && !window.modelIds.includes(member.model))) continue;
    const used = window.usedPercent;
    const reset = Date.parse(window.resetsAt);
    if (!Number.isFinite(used) || used < 0 || used > 100) continue;
    if (window.resetsAt != null && !(reset > now)) continue;
    if (used === 100) {
      if (!Number.isFinite(reset)) continue;
      blockedUntil = Math.max(blockedUntil, reset);
    }
    remaining[window.id] = Number((100 - used).toPrecision(4));
  }
  const complete = member.windows.every(id => id in remaining);
  const result = { status: complete ? "available" : "unknown", remainingPercent: remaining };
  if (blockedUntil) {
    result.status = "exhausted";
    result.resetsAt = new Date(blockedUntil).toISOString();
  }
  return result;
}

export function select(providers, now = Date.now()) {
  const quotas = {};
  for (const member of members) {
    const provider = providers.find(p => p.instanceId === member.id);
    quotas[member.id] = assess(member, provider?.usageLimits, now);
  }
  // Unknown stays in the subscription queue. A read failure cannot authorize paid usage.
  const next = members.find(member => quotas[member.id].status !== "exhausted");
  return { ...quotas, firstCandidate: next?.id ?? "codex-agnxai" };
}

function session(...args) {
  return Bun.spawnSync(["/usr/local/bin/t3", "auth", "session", ...args], {
    cwd: "/", stdout: "pipe", stderr: "ignore", timeout: 2000,
  });
}

async function readProviders() {
  const base = process.env.T3CODE_HOME || join(homedir(), ".t3");
  const { origin, pid } = await Bun.file(join(base, "userdata/server-runtime.json")).json();
  if (!/^http:\/\/127\.0\.0\.1:\d+$/.test(origin) || !Number.isSafeInteger(pid) ||
      statSync(`/proc/${pid}`).uid !== process.getuid()) throw Error("Not a local T3 server");

  const issued = session("issue", "--scope", "orchestration:read", "--ttl", "30s",
    "--label", "T3 quota check", "--json");
  if (!issued.success) throw Error("Session unavailable");
  const { sessionId, token } = JSON.parse(issued.stdout.toString());
  let socket, timer;
  try {
    socket = new WebSocket(origin.replace("http:", "ws:") + "/ws?orchestrationProtocol=2", {
      headers: { Authorization: "Bearer " + token },
    });
    return await new Promise((resolve, reject) => {
      timer = setTimeout(() => reject(Error("Timeout")), 1500);
      socket.onerror = socket.onclose = () => reject(Error("Disconnected"));
      socket.onopen = () => socket.send(JSON.stringify({
        _tag: "Request", id: "1", tag: "server.getConfig", payload: {}, headers: [],
      }));
      socket.onmessage = event => {
        try {
          const reply = JSON.parse(event.data);
          if (reply.requestId !== "1") return;
          const providers = reply.exit?.value?.providers;
          if (!Array.isArray(providers)) throw Error("Missing providers");
          resolve(providers);
        } catch (error) {
          reject(error);
        }
      };
    });
  } finally {
    clearTimeout(timer);
    socket?.close();
    if (!session("revoke", sessionId).success) console.error("临时只读会话撤销失败，30 秒内自动到期。");
  }
}

if (import.meta.main) {
  try {
    console.log(JSON.stringify(select(await readProviders())));
  } catch {
    console.log(JSON.stringify(select([])));
  }
}
