import { createClient } from "genlayer-js";
import { simulator } from "genlayer-js/chains";

export function getGenLayerClient() {
  return createClient({
    chain: simulator,
    endpoint:
      process.env.NEXT_PUBLIC_GENLAYER_RPC ?? "http://localhost:4000/api",
  });
}
