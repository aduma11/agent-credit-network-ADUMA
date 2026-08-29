import { readFileSync } from "fs";
import path from "path";
import {
  TransactionHash,
  TransactionStatus,
  GenLayerClient,
} from "genlayer-js/types";

export default async function main(client: GenLayerClient<any>) {
  const filePath = path.resolve(
    process.cwd(),
    "contracts/AgentCreditNetwork.py",
  );

  const code = new Uint8Array(readFileSync(filePath));

  await client.initializeConsensusSmartContract();

  const tx = await client.deployContract({
    code,
    args: [],
  });

  const receipt = await client.waitForTransactionReceipt({
    hash: tx as TransactionHash,
    retries: 200,
  });

  if (
    receipt.statusName !== TransactionStatus.ACCEPTED &&
    receipt.statusName !== TransactionStatus.FINALIZED
  ) {
    throw new Error(`Deployment failed: ${receipt.statusName}`);
  }

  console.log("AgentCreditNetwork deployed:", receipt);
}
