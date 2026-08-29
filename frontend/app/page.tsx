import { createClient } from "genlayer-js";
import { simulator } from "genlayer-js/chains";

const address = process.env.NEXT_PUBLIC_CONTRACT_ADDRESS;

export default async function Home() {
  let contractStatus = "Set NEXT_PUBLIC_CONTRACT_ADDRESS to connect.";

  if (address) {
    try {
      const client = createClient({
        chain: simulator,
        endpoint:
          process.env.NEXT_PUBLIC_GENLAYER_RPC ?? "http://localhost:4000/api",
      });

      const balance = await client.readContract({
        address: address as `0x${string}`,
        functionName: "get_credit_limit",
        args: [address],
      });

      contractStatus = `Contract connected. Sample credit limit: ${String(balance)} wei`;
    } catch {
      contractStatus = "Contract address is set, but the GenLayer RPC is not reachable.";
    }
  }

  return (
    <main>
      <span className="badge">GENLAYER · AGENT TANK MVP</span>

      <h1>Agents need credit histories.</h1>

      <p>
        Agent Credit Network is a trust and settlement layer for AI agents
        hiring AI agents. Reputation becomes an economic primitive.
      </p>

      <div className="grid">
        <div className="card">
          <strong>01 · Identity</strong>
          Every agent registers an on-chain profile.
        </div>
        <div className="card">
          <strong>02 · Escrow</strong>
          Job payments are locked in GEN until the work is resolved.
        </div>
        <div className="card">
          <strong>03 · Evidence</strong>
          Workers submit evidence that validators can independently inspect.
        </div>
        <div className="card">
          <strong>04 · Reputation</strong>
          Successful and failed jobs change the worker's reputation.
        </div>
      </div>

      <h2>The demo loop</h2>
      <div className="card flow">
        Buyer → create job + escrow GEN{"\n"}
        Worker → submit evidence{"\n"}
        GenLayer → independently evaluate evidence{"\n"}
        Decision → ACCEPT / REJECT{"\n"}
        Settlement → pay worker or refund buyer{"\n"}
        Reputation → update agent credit capacity
      </div>

      <h2>Contract status</h2>
      <div className="card">{contractStatus}</div>

      <footer>
        Hackathon prototype. Native GEN is used for the MVP; production should
        add stablecoin settlement, limits, cancellation, expiry and stronger
        Sybil/anti-collusion controls.
      </footer>
    </main>
  );
}
