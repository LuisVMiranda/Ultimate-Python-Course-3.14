# Month 04: Containers And Local Services

## 🎯 Month Goal

By the end of this month, you will be able to explain what containers do, prepare a small Python service for container builds, write safe container project files, and test the service contract without depending on a live production environment.

Months 01 through 03 taught runtime context, configuration, secrets, shells, processes, Linux paths, and filesystem audits. Month 04 uses those skills to package a local Python service in a way that another teammate can run consistently.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Container mental models | Explain images, containers, build context, ports, and local services. |
| 2 | Python service entrypoints | Build a small HTTP service with configuration and health checks. |
| 3 | Container project files | Write Dockerfile, `.dockerignore`, and compose-style service contracts safely. |
| 4 | Containerized app capstone | Generate, inspect, and test a container-ready Python service project. |

## Lessons

1. `01-container-mental-models-images-and-local-services.md`
2. `02-building-a-small-python-service-entrypoint.md`
3. `03-dockerfiles-build-contexts-and-runtime-users.md`
4. `04-ports-health-checks-and-local-service-contracts.md`
5. `05-testing-container-projects-without-touching-production.md`
6. `06-containerized-python-app-capstone.md`

## Capstone

Build a container-ready Python service project for a small operations team. The project will:

- create a tiny standard-library HTTP service;
- read safe environment configuration;
- expose a `/health` endpoint;
- keep secrets out of image and report files;
- generate a Dockerfile and `.dockerignore`;
- produce a compose-style local service file;
- validate project files with Python tests;
- document how a teammate should build, run, inspect, and stop the service.

## Quality Gates

- Learner can distinguish an image from a running container.
- Learner can explain build context and why `.dockerignore` matters.
- Learner can describe why services need explicit ports, health checks, and shutdown steps.
- Learner can avoid baking secrets, caches, virtual environments, or local output into images.
- Learner can test service behavior and generated project files without requiring production access.
- Learner can explain container limits honestly instead of treating containers as a security boundary by themselves.
