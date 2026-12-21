import "@nomicfoundation/hardhat-toolbox";
import type { HardhatUserConfig } from "hardhat/config";

const config: HardhatUserConfig = {
  solidity: {
    version: "0.8.20",
    settings: {
      optimizer: { enabled: true, runs: 200 }
    }
  },
  networks: {
    hardhat: { chainId: 31337 },
    localhost: {
      url: process.env.DEPLOY_RPC_URL || "http://hardhat:8545",
      chainId: 31337
    }
  }
};

export default config;
