# Containers / Docker
Order of checks: which stage/step failed → the lines just above "exit code" → is it context (COPY), network (pull/apt/npm), platform (arch), permissions, or the app at runtime?
Hidden causes: `.dockerignore` excluding a needed file; build context too large/slow; `apt-get update` in a separate cached layer (stale index); EOL base image repos moved; arm64 laptop builds deployed to amd64; non-root user binding port < 1024; process daemonises so PID 1 exits; secrets baked into layers (security finding).
Runtime: exit 0 immediately = foreground process missing; exit 1 = crash (read logs); exit 137 = killed (memory); exit 139 = segfault (native libs/base image).
Blast radius: base image change affects every service using it.
Prevent: pin base images by digest and rebuild regularly; multi-stage builds; multi-arch buildx in CI; run as non-root by design; hadolint; never ADD secrets (use build secrets).
Read-only commands: `docker manifest inspect <img>`, `docker history <img>`, `docker inspect <container>`, `docker logs <container>`.
