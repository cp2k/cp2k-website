FROM docker.io/library/node:22-alpine

RUN apk add --no-cache python3

WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN ./dokuwiki_to_astro.py
RUN npm run build
RUN mkdir -p /workspace/artifacts && cp -r /app/dist/. /workspace/artifacts/

ENTRYPOINT /bin/sh

#EOF
