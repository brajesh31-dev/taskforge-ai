# Security

Report suspected vulnerabilities privately using [GitHub's repository security page](https://github.com/brajesh31-dev/taskforge-ai/security) if private reporting is available, or email the maintainer at brajesh31.work@gmail.com. Include the affected revision, impact and environment. Share secrets and sensitive logs through a mutually agreed secure channel.

## Trust model

Built-in tasks solve ordinary Click feature requests. Native runs disable networking, drop capabilities except the filesystem capability used for bind-mounted output, and use read-only input mounts. Harbor configures a separate verifier and a non-root agent. Building images and querying upstream require network access.

The verifier executes candidate code in the same Python process as tests. It assumes candidate code is cooperative and the corpus is trusted. Bundled tests and reference solutions are public. Run only reviewed drafts and patches in disposable environments without sensitive directories, a Docker socket, or credentials in task containers. The Claude CLI backend runs locally in a Git worktree and inherits the permissions of its process.

This release candidate has no isolation assurance for arbitrary adversarial code. Container configuration changes require a new Docker and Harbor benchmark run before stable release.
