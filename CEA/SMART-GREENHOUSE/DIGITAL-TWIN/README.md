# Digital Twin & Web3 Prototype

**Maturity:** prototype sources; end-to-end execution is not verified. The root `./bootstrap.sh` wrapper validates the local Compose contract and provides explicit `--up`, `--deploy`, and `--down` actions; it does not claim E2E verification.

## Architecture

```text
Edge → MQTT/Mosquitto → Twin Engine → Relayer → EVM → TwinToken
```

The documented target flow is Edge → MQTT/Mosquitto → Twin Engine → Relayer → local EVM. Operational state is intended to remain off-chain; the EVM is a proposed registration/integrity reference. This is design intent, not verified deployment behavior.

## Source layout

- `docker/` contains the Compose file, Mosquitto configuration, edge emulator, twin engine, and relayer.
- `web3/` contains the Hardhat project, deployment script, and contract sources.

Run `./bootstrap.sh --check` first. `--up` requires a local `.env` with a deployed `CONTRACT_ADDRESS`; `--deploy` starts the local Hardhat node and runs the deployment profile but does not edit `.env`. Keep the printed contract address local and set it explicitly before `--up`.

The Compose file is under `docker/`, not at the project root. Review `docker/docker-compose.yml` and its required environment values before starting services. The `web3-deployer` service is behind the `deployment` profile. Do not use production keys or expose the local chain/relayer publicly.

## Verification required

- Confirm Compose configuration and required non-production keys.
- Build each container from a clean environment.
- Run contract tests and deploy to the local Hardhat node.
- Trace one telemetry event through MQTT, twin engine, relayer, and transaction receipt.
- Record versions, logs, resulting contract address, and failure cases.

Until that evidence exists, claims of complete bootstrap or E2E verification are unverified.
