#!/usr/bin/env bash
set -euo pipefail

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
COMPOSE_FILE="$ROOT/docker/docker-compose.yml"
ENV_FILE="$ROOT/.env"

compose() {
    docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" "$@"
}

require_files() {
    test -f "$COMPOSE_FILE" || { printf 'missing Compose file: %s\n' "$COMPOSE_FILE" >&2; exit 2; }
    test -f "$ENV_FILE" || {
        printf 'missing %s; copy .env.example and set local non-production values\n' "$ENV_FILE" >&2
        exit 2
    }
}

require_daemon() {
    docker info >/dev/null 2>&1 || {
        printf 'Docker daemon is unavailable; start it before using --up or --deploy\n' >&2
        exit 3
    }
}

require_runtime_env() {
    test -n "${RELAYER_PRIVATE_KEY:-}" && test -n "${CONTRACT_ADDRESS:-}" || {
        printf 'RELAYER_PRIVATE_KEY and CONTRACT_ADDRESS must be set in %s\n' "$ENV_FILE" >&2
        exit 2
    }
}

check() {
    require_files
    compose config --quiet
    printf 'Compose configuration: OK\n'
    if grep -Eq '^RELAYER_PRIVATE_KEY=[^[:space:]]+' "$ENV_FILE" &&
       grep -Eq '^CONTRACT_ADDRESS=[^[:space:]]+' "$ENV_FILE"; then
        printf 'Runtime environment: present\n'
    else
        printf 'Runtime environment: incomplete (deployment is not ready)\n'
    fi
}

usage() {
    cat <<'EOF'
Usage: ./bootstrap.sh [--check|--up|--deploy|--down]

  --check   validate files, environment shape, and Compose syntax (default)
  --up      start the local twin runtime; requires Docker and CONTRACT_ADDRESS
  --deploy  start local Hardhat and run the deployment profile; prints the address
  --down    stop and remove the local Compose runtime
EOF
}

main() {
    action=${1:---check}
    case "$action" in
        --check)
            require_files
            check
            ;;
        --up)
            require_files
            require_daemon
            set -a
            . "$ENV_FILE"
            set +a
            require_runtime_env
            compose up -d
            ;;
        --deploy)
            require_files
            require_daemon
            compose up -d hardhat
            compose run --rm web3-deployer
            ;;
        --down)
            require_files
            require_daemon
            compose down
            ;;
        --help|-h)
            usage
            ;;
        *)
            usage >&2
            exit 2
            ;;
    esac
}

main "$@"