FROM node:22-bookworm-slim

WORKDIR /app

COPY package.json package-lock.json* ./
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi

COPY hardhat.config.ts ./
COPY tsconfig.json ./
COPY contracts ./contracts
COPY scripts ./scripts

CMD ["npx","hardhat","node","--hostname","0.0.0.0","--port","8545"]
