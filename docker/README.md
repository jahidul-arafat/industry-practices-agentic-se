# Course image

One Docker image holds every tool, all course materials, datasets and practice sets.
It runs on Windows, macOS and Linux, so students skip the setup problems.

**Image:** [`jahidularafat/agentic-se-course`](https://hub.docker.com/r/jahidularafat/agentic-se-course)

## Do this

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows, macOS) or [Docker Engine](https://docs.docker.com/engine/install/) (Linux).
2. Get the image: `docker pull jahidularafat/agentic-se-course`
3. Open the course website offline: `docker run -p 8080:8080 jahidularafat/agentic-se-course course-portal`, then go to http://localhost:8080
4. Work in your team repository: run the image from that folder (commands in the [full guide](details.md#option-3-plain-docker-in-a-terminal)).
5. Inside the image, run `course-check` to see what is ready.

No Docker at all? Use [GitHub Codespaces](details.md#option-1-github-codespaces-no-install-at-all) in the browser.

| Need | Go to |
|---|---|
| VS Code with the image | [Dev Containers](details.md#option-2-vs-code--dev-containers-recommended-on-your-laptop) |
| The local AI model | [Track 2 with Ollama](details.md#the-local-model-track-2) |
| Something is broken | [Troubleshooting](details.md#troubleshooting) |
| Instructors: weekly updates | [Updating the image](details.md#for-instructors-updating-the-image-each-week) |

[← Course home](../README.md)
