---
name: secure-docker
description: Build or review a Dockerfile, Docker Compose service or container deployment for a website. Use when choosing build inputs, passing secrets, setting runtime permissions, publishing ports or preparing a production image.
---

# Docker builds and running containers

Start at the build command. A Dockerfile inside `web/` might still receive the entire repository as its build context. Check the context path, ignore file, selected stage and actual deployment overrides.

## What goes into the image?

Follow each `COPY` and `ADD` through the stages. Keep local environment files, credentials, backups and repository history out of the context. Copy only what each stage needs. Deleting a file in a later layer can leave an earlier copy behind.

If a private package download needs credentials, use the build system's secret mount for that step. Keep credentials out of `ARG`, `ENV`, command text, logs and exported caches. Check where the package manager writes its configuration. A temporary mount cannot stop a build script from copying the contents elsewhere.

Choose a maintained base image and document how updates reach the project. If the team pins a digest, make sure someone checks for updates. Inspect the final stage for build tools and development dependencies the app no longer needs.

## What can the process do?

Read the service definition alongside the image. Check the effective user, mounted paths, capabilities, network access, published ports and resource limits. Flag privileged mode, host namespace access and an engine socket mount for explicit justification. Keep database and worker ports internal where possible.

Run as a non-root user when the app supports it. Before making the root filesystem read-only, list where the app writes sessions, temporary uploads, logs and caches. Provide the minimum writable directories with the right ownership. Pass runtime secrets only to the services that use them.

## Verify startup and one ordinary request

A build executes code. Review the build instructions, hooks, images and entrypoint first. Use an approved, isolated local runner with trusted inputs, no live secrets and no production mounts. If the runner needs network access, a remote builder or a privileged daemon that the user hasn't approved, limit the work to a file review.

1. Use a harmless, unique marker in a test file excluded from the build context. Verify it is absent from the test image layers and build output without printing their contents.
2. Check the effective user and service bindings. Start the app with fake settings, then exercise a health check and one request that writes temporary data.
3. Confirm the app can use the intended directory and cannot write to the code directory. Verify cleanup after a failed upload.

For reviews, give the smallest proposed patch, the startup risk and a rollback step. For approved changes, keep the smoke test in the project. Report image checks and runtime checks separately. Never push an image, prune shared resources or restart a live service.

[Build secrets](https://docs.docker.com/build/building/secrets/) · [Dockerfile practices](https://docs.docker.com/build/building/best-practices/)
