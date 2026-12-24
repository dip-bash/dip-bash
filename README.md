

<a href="https://dip-bash.github.io/">
  <img width="100%" alt="header" src="https://github.com/user-attachments/assets/76df079e-05cb-4659-acb5-ca3a9f3b700c" />
</a>

```yaml
 dip-bash -------------------------------------------------------------------  #+==+*#%%#*==-===+++======++++++
. OS: .............................................. Linux[Debian, Nix, Arch]  =:::=*##*=---+*###****+++===++++
. Uptime: ...................................... 23 years, 07 months, 05 days  :  :=**+=::-=*#*+====++**++=====
. Editor: ............................................. Neovim, Helix, VScode  : .-+*#+-::-+**=:..:-=+***++====
                                                                               -:-+#%%*=--=+*+-. .::-+*##*+====
. Languages.Programming: ..................................... Golang, Python  +==*%@@%*=-=+++=:..:-=*%%#*+=---
. Database.Tools: ................................ SQLite3, Supabase, MongoDB  #+++#@@@#+---==+==++*%%@%#+=----
. DevOps.Tools: .................... Docker, Nginx, GitHub Actions, Terraform  %*===*%@%*=:...:-=+*##%#*+===---
. Cloud.Tools: ................................... AWS[EC2, S3, RDS, IAM ...]  %*=-:-+#%%*=:.   .:-==++++++==--
                                                                               ##*=-:-=*##*+=:...:-=+**##**+=-:
. Hobbies.Software: .... Try And Make Opensource Tools[CLI], Make Novel Games  ****=-::-==++++++**#%%@@%#*+-:::
                                                                               -=+**+=-:..::-=+*##%%%%#*+=::..:
 Contact --------------------------------------------------------------------  .:-=++++=-:::::-=++***+==-::.::-
. Email.Work: .................................... saumyadip.social@gmail.com  :::--=++*+++++++++++++==--::::-=
. Linkedin.Work: .......................................... saumyadipjana2003  +=----==+**###%%%###**+=--:::-==
. Portfolio.Work: .............................................. saumyadip.in  #***++==++***#####**+=--::::-=+*
                                                                               ######***+++++++==--::::::-==+*#
 GitHub Stats ---------------------------------------------------------------  *****##****++==--:::::::--=+****
. Repos: .......................... 22 {Contributed: 22} | Stars: ........ 47  =============---:::::---=++*****
. Commits: ......................................... 475 | Followers: ..... 5  :--------:::::::::---==+**######
. Lines of Code on GitHub: ...................... 35,930 (53,842++, 17,912--)  ..:::::::::-----==++**##%%%%%##*
```

**Network Engineering · Cloud Infrastructure · Linux Administration · DevOps**

Computer Science and Engineering graduate with hands-on experience in Linux systems, network troubleshooting, virtualization and infrastructure automation. I build open-source systems tools in Go, Python and Bash, and experiment with self-managed cloud infrastructure and remote development environments.

[Portfolio](https://dip-bash.github.io/) · [LinkedIn](https://www.linkedin.com/in/dip-bash/) · [Email](mailto:saumyadip.social@gmail.com)

## Technical skills

| Domain | Technologies & concepts |
| :--- | :--- |
| **Networking** | TCP/IP, IPv4 addressing, subnetting, routing, DNS, DHCP, NAT, IP forwarding, TAP interfaces, SSH tunneling, Nmap, Wireshark |
| **Linux & system administration** | Debian, Ubuntu, Fedora, systemd, process management, file permissions, SSH, tmux, shell scripting |
| **Cloud & virtualization** | AWS (EC2, S3, IAM), Firecracker microVMs, KVM, Docker |
| **DevOps & automation** | Git, GitHub Actions, CI/CD, Bash, Make, automated builds and releases |
| **Programming** | Go, Python, Bash, SQLite |
| **Familiar with** | Terraform, Nginx, AWS RDS |

## Featured projects

### [HLKO — Hybrid LLM & Kernel Orchestrator](https://github.com/hlko-cli/hlko)

A terminal-based infrastructure management tool for administering SSH servers and Firecracker microVMs on remote Linux hosts.

[Project website](https://hlko-cli.github.io/)

- Manages microVM creation, startup, shutdown, restart and removal over SSH without requiring a dedicated server agent.
- Provisions guest disks from OS templates and cleans up TAP interfaces and NAT rules when removing microVMs.
- Stores SSH credentials in an encrypted vault using AES-256-GCM and Argon2id, with SSH host-key pinning.
- Supports local SQLite storage and an account-server integration with TOTP authentication.
- Built on hands-on Firecracker and KVM experiments on local Linux hosts and AWS EC2.

`Go` `Firecracker` `KVM` `SSH` `Linux networking` `AWS EC2` `SQLite`

### [T-Strip](https://github.com/dip-bash/tstrip) — Terminal multiplexer

A Go-based terminal workspace manager for local and remote Linux environments.

[Project website](https://t-strip.github.io/)

- Persistent sessions with detach and reattach support, including across SSH disconnections.
- Client-server architecture with Unix sockets and independent terminal panes.
- Scriptable CLI for session control, task execution and workspace management.
- Cross-compilation for Linux amd64 and arm64.

`Go` `Linux` `SSH` `Unix sockets` `CLI automation`

### [GHGet](https://github.com/ghget/ghget) — Tool and configuration installer

A Go-based TUI for discovering and installing tools and configurations from public GitHub repositories.

[Project website](https://ghget.github.io/)

- Scans repositories concurrently for installation scripts and supports interactive fuzzy filtering.
- Provides script inspection before execution and flags hidden terminal control characters.
- Runs approved scripts interactively, simplifying repeatable tool installation and environment setup.

`Go` `GitHub API` `Bash` `Concurrency` `Automation`

### [Basic Network Sniffer](https://github.com/dip-bash/Basic_Network_Sniffer) — Packet analysis

A Python networking utility for capturing and inspecting raw Ethernet frames.

- Captures frames using Linux raw sockets.
- Parses source and destination MAC addresses and Ethernet protocol identifiers.
- Displays raw packet data in hexadecimal for inspection.

`Python` `Raw sockets` `Ethernet` `Packet analysis`

### [kiipr](https://github.com/dip-bash/kiipr) — Linux system utility

A terminal-based clipboard manager with a background daemon, persistent history and reusable command snippets.

[Project website](https://kiipr.github.io/)

- Supports Wayland, X11 and TTY environments with SQLite storage.
- Includes systemd user-service integration and cross-architecture Linux builds.
- Automates tagged releases through GitHub Actions, with checksum-verified installation.

`Go` `Linux` `systemd` `SQLite` `GitHub Actions`

## Engineering interests

- Network operations and troubleshooting
- Cloud infrastructure and platform engineering
- Infrastructure automation and reproducible deployments
- Observability, reliability and incident response

---

Open to entry-level opportunities in **Network Engineering, Linux Administration, Cloud Operations and DevOps**.

<img src="https://ryme.md/api/render/sleek-github-stats?u=dip-bash&bg=0d0d10&fg=f7f7fb&accent=dc2626&muted=a5a5b3" width="100%" alt="Sleek GitHub">
