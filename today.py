import datetime
from dateutil import relativedelta
import requests
import os
import time
import hashlib
import math
import random

REQUEST_TIMEOUT = 30  # seconds; without a timeout a stalled request hangs forever
CACHE_DIR = "cache"

# ---------------------------------------------------------------------------
# README TEXT SECTIONS - edit only these two blocks to change README.md text.
#
# TOP_SECTION    -> written ABOVE the about + ASCII art block
# BOTTOM_SECTION -> written BELOW the about + ASCII art block
#
# Put plain Markdown / HTML between the triple quotes. It is copied into
# README.md exactly as typed (raw string, so backslashes are safe).
# Leave a section empty to skip it. Do not type three single quotes inside.
# ---------------------------------------------------------------------------
TOP_SECTION = r'''
<a href="https://dip-bash.github.io/">
  <img width="100%" alt="header" src="https://github.com/user-attachments/assets/76df079e-05cb-4659-acb5-ca3a9f3b700c" />
</a>
'''

BOTTOM_SECTION = r'''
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
'''


def require_env(name):
    """
    Returns an environment variable or exits with a readable error message.
    """
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"Missing required environment variable: {name}")
    return value


# Fine-grained personal access token with All Repositories access
HEADERS = {"authorization": "token " + require_env("ACCESS_TOKEN")}
USER_NAME = require_env("USER_NAME")
QUERY_COUNT = {
    "user_getter": 0,
    "follower_getter": 0,
    "graph_repos_stars": 0,
    "recursive_loc": 0,
    "graph_commits": 0,
    "loc_query": 0,
}


def daily_readme(birthday):
    """
    Returns the length of time since I was born
    e.g. 'XX years, XX months, XX days'
    """
    diff = relativedelta.relativedelta(datetime.datetime.today(), birthday)
    return "{} {}, {:02d} {}, {:02d} {}{}".format(
        diff.years,
        "year" + format_plural(diff.years),
        diff.months,
        "month" + format_plural(diff.months),
        diff.days,
        "day" + format_plural(diff.days),
        " 🎂" if (diff.months == 0 and diff.days == 0) else "",
    )


def format_plural(unit):
    """
    Returns a properly formatted number
    """
    return "s" if unit != 1 else ""


def simple_request(func_name, query, variables):
    """
    Returns a request, or raises an Exception if the response does not succeed.
    """
    request = requests.post(
        "https://api.github.com/graphql",
        json={"query": query, "variables": variables},
        headers=HEADERS,
        timeout=REQUEST_TIMEOUT,
    )
    if request.status_code == 200:
        return request
    raise Exception(
        func_name, " has failed with a", request.status_code, request.text, QUERY_COUNT
    )


def graph_commits(start_date, end_date):
    """
    Uses GitHub's GraphQL v4 API to return my total commit count
    """
    query_count("graph_commits")
    query = """
    query($start_date: DateTime!, $end_date: DateTime!, $login: String!) {
        user(login: $login) {
            contributionsCollection(from: $start_date, to: $end_date) {
                contributionCalendar {
                    totalContributions
                }
            }
        }
    }"""
    variables = {"start_date": start_date, "end_date": end_date, "login": USER_NAME}
    request = simple_request(graph_commits.__name__, query, variables)
    return int(
        request.json()["data"]["user"]["contributionsCollection"][
            "contributionCalendar"
        ]["totalContributions"]
    )


def graph_repos_stars(count_type, owner_affiliation, cursor=None, add_loc=0, del_loc=0):
    """
    Returns repository or star totals for repositories owned by the user.

    The REST endpoint exposes the same public repository totals shown on the
    user's GitHub profile and avoids incomplete GraphQL stargazer responses.
    """
    if count_type in {"repos", "stars"} and owner_affiliation == ["OWNER"]:
        return rest_owned_repository_count(count_type)

    query_count("graph_repos_stars")
    query = """
    query ($owner_affiliation: [RepositoryAffiliation], $login: String!, $cursor: String) {
        user(login: $login) {
            repositories(first: 100, after: $cursor, ownerAffiliations: $owner_affiliation) {
                totalCount
                edges {
                    node {
                        ... on Repository {
                            nameWithOwner
                            stargazers {
                                totalCount
                            }
                        }
                    }
                }
                pageInfo {
                    endCursor
                    hasNextPage
                }
            }
        }
    }"""
    variables = {
        "owner_affiliation": owner_affiliation,
        "login": USER_NAME,
        "cursor": cursor,
    }
    request = simple_request(graph_repos_stars.__name__, query, variables)
    repositories = request.json()["data"]["user"]["repositories"]
    if count_type == "repos":
        return repositories["totalCount"]
    if count_type == "stars":
        return stars_counter(repositories["edges"])
    raise ValueError(f"Unsupported repository count type: {count_type}")


def rest_owned_repository_count(count_type):
    """
    Return a count from all public repositories owned by the user.
    """
    repositories = []
    page = 1

    while True:
        response = requests.get(
            f"https://api.github.com/users/{USER_NAME}/repos",
            params={"type": "owner", "per_page": 100, "page": page},
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
        )
        if response.status_code != 200:
            raise Exception(
                "rest_owned_repository_count has failed with a",
                response.status_code,
                response.text,
                QUERY_COUNT,
            )

        page_repositories = response.json()
        if not isinstance(page_repositories, list):
            raise Exception(
                "rest_owned_repository_count returned an invalid response",
                page_repositories,
            )

        repositories.extend(page_repositories)
        if len(page_repositories) < 100:
            break
        page += 1

    if count_type == "repos":
        return len(repositories)
    if count_type == "stars":
        return sum(repository.get("stargazers_count", 0) for repository in repositories)
    raise ValueError(f"Unsupported repository count type: {count_type}")


def recursive_loc(
    owner,
    repo_name,
    data,
    cache_comment,
    addition_total=0,
    deletion_total=0,
    my_commits=0,
    cursor=None,
):
    """
    Uses GitHub's GraphQL v4 API and cursor pagination to fetch 100 commits from a repository at a time
    """
    query_count("recursive_loc")
    query = """
    query ($repo_name: String!, $owner: String!, $cursor: String) {
        repository(name: $repo_name, owner: $owner) {
            defaultBranchRef {
                target {
                    ... on Commit {
                        history(first: 100, after: $cursor) {
                            totalCount
                            edges {
                                node {
                                    ... on Commit {
                                        committedDate
                                    }
                                    author {
                                        user {
                                            id
                                        }
                                    }
                                    deletions
                                    additions
                                }
                            }
                            pageInfo {
                                endCursor
                                hasNextPage
                            }
                        }
                    }
                }
            }
        }
    }"""
    variables = {"repo_name": repo_name, "owner": owner, "cursor": cursor}
    request = requests.post(
        "https://api.github.com/graphql",
        json={"query": query, "variables": variables},
        headers=HEADERS,
        timeout=REQUEST_TIMEOUT,
    )
    if request.status_code == 200:
        if request.json()["data"]["repository"]["defaultBranchRef"] is not None:
            return loc_counter_one_repo(
                owner,
                repo_name,
                data,
                cache_comment,
                request.json()["data"]["repository"]["defaultBranchRef"]["target"][
                    "history"
                ],
                addition_total,
                deletion_total,
                my_commits,
            )
        else:
            return 0, 0, 0
    force_close_file(data, cache_comment)
    if request.status_code == 403:
        raise Exception(
            "Too many requests in a short amount of time!\nYou've hit the non-documented anti-abuse limit!"
        )
    raise Exception(
        "recursive_loc() has failed with a",
        request.status_code,
        request.text,
        QUERY_COUNT,
    )


def loc_counter_one_repo(
    owner,
    repo_name,
    data,
    cache_comment,
    history,
    addition_total,
    deletion_total,
    my_commits,
):
    """
    Recursively call recursive_loc; only adds the LOC value of commits authored by me
    """
    for node in history["edges"]:
        if node["node"]["author"]["user"] == OWNER_ID:
            my_commits += 1
            addition_total += node["node"]["additions"]
            deletion_total += node["node"]["deletions"]

    if history["edges"] == [] or not history["pageInfo"]["hasNextPage"]:
        return addition_total, deletion_total, my_commits
    else:
        return recursive_loc(
            owner,
            repo_name,
            data,
            cache_comment,
            addition_total,
            deletion_total,
            my_commits,
            history["pageInfo"]["endCursor"],
        )


def loc_query(
    owner_affiliation, comment_size=0, force_cache=False, cursor=None, edges=None
):
    """
    Uses GitHub's GraphQL v4 API to query all the repositories I have access to
    """
    if edges is None:  # a `edges=[]` default would be shared between calls
        edges = []
    query_count("loc_query")
    query = """
    query ($owner_affiliation: [RepositoryAffiliation], $login: String!, $cursor: String) {
        user(login: $login) {
            repositories(first: 60, after: $cursor, ownerAffiliations: $owner_affiliation) {
            edges {
                node {
                    ... on Repository {
                        nameWithOwner
                        defaultBranchRef {
                            target {
                                ... on Commit {
                                    history {
                                        totalCount
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                pageInfo {
                    endCursor
                    hasNextPage
                }
            }
        }
    }"""
    variables = {
        "owner_affiliation": owner_affiliation,
        "login": USER_NAME,
        "cursor": cursor,
    }
    request = simple_request(loc_query.__name__, query, variables)
    if request.json()["data"]["user"]["repositories"]["pageInfo"]["hasNextPage"]:
        edges += request.json()["data"]["user"]["repositories"]["edges"]
        return loc_query(
            owner_affiliation,
            comment_size,
            force_cache,
            request.json()["data"]["user"]["repositories"]["pageInfo"]["endCursor"],
            edges,
        )
    else:
        return cache_builder(
            edges + request.json()["data"]["user"]["repositories"]["edges"],
            comment_size,
            force_cache,
        )


def cache_builder(edges, comment_size, force_cache, loc_add=0, loc_del=0):
    """
    Checks each repository in edges to see if it has been updated since the last time it was cached
    """
    cached = True
    os.makedirs(CACHE_DIR, exist_ok=True)
    filename = cache_path()
    try:
        with open(filename, "r") as f:
            data = f.readlines()
    except FileNotFoundError:
        data = []
        if comment_size > 0:
            for _ in range(comment_size):
                data.append(
                    "This line is a comment block. Write whatever you want here.\n"
                )
        with open(filename, "w") as f:
            f.writelines(data)

    # Rebuild if the repository list changed in any way (not only its length):
    # a deleted + newly created repo keeps the count equal but shifts the hashes.
    expected_hashes = [
        hashlib.sha256(edge["node"]["nameWithOwner"].encode("utf-8")).hexdigest()
        for edge in edges
    ]
    cached_hashes = [line.split()[0] for line in data[comment_size:] if line.strip()]
    if cached_hashes != expected_hashes or force_cache:
        cached = False
        flush_cache(edges, filename, comment_size)
        with open(filename, "r") as f:
            data = f.readlines()

    cache_comment = data[:comment_size]
    data = data[comment_size:]
    for index in range(len(edges)):
        repo_hash, commit_count, *__ = data[index].split()
        if (
            repo_hash
            == hashlib.sha256(
                edges[index]["node"]["nameWithOwner"].encode("utf-8")
            ).hexdigest()
        ):
            try:
                if (
                    int(commit_count)
                    != edges[index]["node"]["defaultBranchRef"]["target"]["history"][
                        "totalCount"
                    ]
                ):
                    owner, repo_name = edges[index]["node"]["nameWithOwner"].split("/")
                    loc = recursive_loc(owner, repo_name, data, cache_comment)
                    data[index] = (
                        repo_hash
                        + " "
                        + str(
                            edges[index]["node"]["defaultBranchRef"]["target"][
                                "history"
                            ]["totalCount"]
                        )
                        + " "
                        + str(loc[2])
                        + " "
                        + str(loc[0])
                        + " "
                        + str(loc[1])
                        + "\n"
                    )
            except TypeError:
                data[index] = repo_hash + " 0 0 0 0\n"
    with open(filename, "w") as f:
        f.writelines(cache_comment)
        f.writelines(data)
    for line in data:
        loc = line.split()
        loc_add += int(loc[3])
        loc_del += int(loc[4])
    return [loc_add, loc_del, loc_add - loc_del, cached]


def flush_cache(edges, filename, comment_size):
    """
    Wipes the cache file
    """
    with open(filename, "r") as f:
        data = []
        if comment_size > 0:
            data = f.readlines()[:comment_size]
    with open(filename, "w") as f:
        f.writelines(data)
        for node in edges:
            f.write(
                hashlib.sha256(
                    node["node"]["nameWithOwner"].encode("utf-8")
                ).hexdigest()
                + " 0 0 0 0\n"
            )


def force_close_file(data, cache_comment):
    """
    Forces the file to close, preserving whatever data was written to it
    """
    filename = cache_path()
    with open(filename, "w") as f:
        f.writelines(cache_comment)
        f.writelines(data)
    print(
        "There was an error while writing to the cache file. The file,",
        filename,
        "has had the partial data saved and closed.",
    )


def stars_counter(data):
    """
    Count total stars in repositories owned by me (Safe Version)
    """
    total_stars = 0
    if not data:
        return total_stars

    for edge in data:
        if edge and isinstance(edge, dict):
            node = edge.get("node", {})
            if node and isinstance(node, dict):
                stargazers = node.get("stargazers", {})
                if stargazers and "totalCount" in stargazers:
                    total_stars += stargazers["totalCount"]
    return total_stars


SHADES = " .:-=+*#%@"  # darkest -> brightest gradient used for the ASCII art
ART_WIDTH = 32
ART_HEIGHT = 21
LEFT_WIDTH = 77  # width of the text column; the art starts 2 spaces after it


def _to_shades(grid):
    """
    Min-max normalises a 2D grid of floats and maps it onto SHADES.
    Using len(SHADES) buckets (clamped) lets every shade, including both ends,
    show up instead of the brightest one appearing for a single cell only.
    """
    flat = [v for row in grid for v in row]
    low, high = min(flat), max(flat)
    span = (high - low) or 1.0
    last = len(SHADES) - 1
    return [
        "".join(SHADES[min(last, int((v - low) / span * len(SHADES)))] for v in row)
        for row in grid
    ]


def generate_clouds(width, height):
    """
    Blends random smooth peaks into organic cloud/terrain patterns.
    """
    peaks = [
        (
            random.uniform(0, width - 1),
            random.uniform(0, height - 1),
            random.uniform(3.0, width * 0.6),
            random.uniform(3.0, height * 0.6),
            random.uniform(0.4, 1.0),
        )
        for _ in range(random.randint(5, 9))
    ]

    grid = []
    for y in range(height):
        row = []
        for x in range(width):
            val = sum(
                strength * max(0.0, 1.0 - math.hypot((x - px) / sx, (y - py) / sy))
                for px, py, sx, sy, strength in peaks
            )
            row.append(val + random.uniform(-0.03, 0.03))
        grid.append(row)
    return _to_shades(grid)


def generate_ripples(width, height):
    """
    Combines interfering sine waves into a textured interference pattern.
    """
    sources = [
        (
            random.uniform(0, width),
            random.uniform(0, height),
            random.uniform(0.35, 0.85),
            random.uniform(0, math.tau),
        )
        for _ in range(random.randint(2, 4))
    ]

    grid = []
    for y in range(height):
        row = []
        for x in range(width):
            # y is doubled to compensate for terminal characters being ~2x taller than wide
            row.append(
                sum(
                    math.sin(math.hypot(x - sx, (y - sy) * 2.0) * freq + phase)
                    for sx, sy, freq, phase in sources
                )
            )
        grid.append(row)
    return _to_shades(grid)


def generate_random_art(width=ART_WIDTH, lines=ART_HEIGHT):
    """
    Returns `lines` strings of procedural ASCII art, each `width` characters wide.
    Randomly picks between the cloud and ripple generators.
    """
    return random.choice([generate_clouds, generate_ripples])(width, lines)


def dotted(label, value, width=LEFT_WIDTH):
    """
    'label ........ value' padded with dots to exactly `width` characters,
    so the art column stays aligned whatever the length of the value is.
    """
    value = str(value)
    dots = max(1, width - len(label) - len(value) - 2)
    return f"{label} {'.' * dots} {value}"


def header(title, width=LEFT_WIDTH):
    """
    ' title -----' padded with dashes to exactly `width` characters.
    """
    return f" {title} " + "-" * max(1, width - len(title) - 2)


def two_columns(left, right, left_width=56, width=LEFT_WIDTH):
    """
    Two dotted entries separated by ' | ', each given as a (label, value) tuple.
    """
    left_text = dotted(left[0], left[1], left_width)
    right_text = dotted(right[0], right[1], width - left_width - 3)
    return f"{left_text} | {right_text}"


def generate_markdown(
    filename,
    age_data,
    commit_data,
    star_data,
    repo_data,
    contrib_data,
    follower_data,
    loc_data,
):
    """
    Generates a terminal-formatted YAML code block and writes it to a Markdown file.
    """
    art = generate_random_art(ART_WIDTH, ART_HEIGHT)

    rows = [
        header(USER_NAME),
        dotted(". OS:", "Linux[Debian, Nix, Arch]"),
        dotted(". Uptime:", age_data),
        dotted(". Editor:", "Neovim, Helix, VScode"),
        "",
        dotted(". Languages.Programming:", "Golang, Python"),
        dotted(". Database.Tools:", "SQLite3, Supabase, MongoDB"),
        dotted(". DevOps.Tools:", "Docker, Nginx, GitHub Actions, Terraform"),
        dotted(". Cloud.Tools:", "AWS[EC2, S3, RDS, IAM ...]"),
        "",
        dotted(
            ". Hobbies.Software:", "Try And Make Opensource Tools[CLI], Make Novel Games"
        ),
        "",
        header("Contact"),
        dotted(". Email.Work:", "saumyadip.social@gmail.com"),
        dotted(". Linkedin.Work:", "saumyadipjana2003"),
        dotted(". Portfolio.Work:", "saumyadip.in"),
        "",
        header("GitHub Stats"),
        two_columns(
            (". Repos:", f"{repo_data} {{Contributed: {contrib_data}}}"),
            ("Stars:", star_data),
        ),
        two_columns((". Commits:", commit_data), ("Followers:", follower_data)),
        dotted(
            ". Lines of Code on GitHub:",
            f"{loc_data[2]} ({loc_data[0]}++, {loc_data[1]}--)",
        ),
    ]
    assert len(rows) == len(art), "art height must match the number of text rows"

    body = "\n".join(
        f"{row.ljust(LEFT_WIDTH)}  {art_line}".rstrip()
        for row, art_line in zip(rows, art)
    )
    top = TOP_SECTION.strip("\n")
    bottom = BOTTOM_SECTION.strip("\n")
    parts = [top, f"```yaml\n{body}\n```", bottom]
    content = "\n\n" + "\n\n".join(part for part in parts if part.strip()) + "\n"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Successfully generated {filename}!")


def commit_counter(comment_size):
    """
    Counts up my total commits, using the cache file created by cache_builder.
    """
    total_commits = 0
    with open(cache_path(), "r") as f:
        data = f.readlines()
    data = data[comment_size:]
    for line in data:
        if line.strip():
            total_commits += int(line.split()[2])
    return total_commits


def user_getter(username):
    """
    Returns the account ID and creation time of the user
    """
    query_count("user_getter")
    query = """
    query($login: String!){
        user(login: $login) {
            id
            createdAt
        }
    }"""
    variables = {"login": username}
    request = simple_request(user_getter.__name__, query, variables)
    return {"id": request.json()["data"]["user"]["id"]}, request.json()["data"]["user"][
        "createdAt"
    ]


def follower_getter(username):
    """
    Returns the number of followers of the user
    """
    query_count("follower_getter")
    query = """
    query($login: String!){
        user(login: $login) {
            followers {
                totalCount
            }
        }
    }"""
    request = simple_request(follower_getter.__name__, query, {"login": username})
    return int(request.json()["data"]["user"]["followers"]["totalCount"])


def cache_path():
    """
    Path of this user's LOC cache file
    """
    return os.path.join(
        CACHE_DIR, hashlib.sha256(USER_NAME.encode("utf-8")).hexdigest() + ".txt"
    )


def query_count(funct_id):
    """
    Counts how many times the GitHub GraphQL API is called
    """
    global QUERY_COUNT
    QUERY_COUNT[funct_id] += 1


def perf_counter(funct, *args):
    """
    Calculates the time it takes for a function to run
    """
    start = time.perf_counter()
    funct_return = funct(*args)
    return funct_return, time.perf_counter() - start


def formatter(query_type, difference, funct_return=False, whitespace=0):
    """
    Prints a formatted time differential
    """
    print("{:<23}".format("   " + query_type + ":"), sep="", end="")
    if difference > 1:
        print("{:>12}".format("%.4f" % difference + " s "))
    else:
        print("{:>12}".format("%.4f" % (difference * 1000) + " ms"))
    if whitespace:
        return f"{'{:,}'.format(funct_return): <{whitespace}}"
    return funct_return


if __name__ == "__main__":
    print("Calculation times:")
    user_data, user_time = perf_counter(user_getter, USER_NAME)
    OWNER_ID, acc_date = user_data
    formatter("account data", user_time)

    # Calculate age/uptime (Change the hardcoded birthday to yours if desired)
    age_data, age_time = perf_counter(daily_readme, datetime.datetime(2003, 5, 19))
    formatter("age calculation", age_time)

    total_loc, loc_time = perf_counter(
        loc_query, ["OWNER", "COLLABORATOR", "ORGANIZATION_MEMBER"], 7
    )
    formatter("LOC (cached)" if total_loc[-1] else "LOC (no cache)", loc_time)

    commit_data, commit_time = perf_counter(commit_counter, 7)
    star_data, star_time = perf_counter(graph_repos_stars, "stars", ["OWNER"])
    repo_data, repo_time = perf_counter(graph_repos_stars, "repos", ["OWNER"])
    contrib_data, contrib_time = perf_counter(
        graph_repos_stars, "repos", ["OWNER", "COLLABORATOR", "ORGANIZATION_MEMBER"]
    )
    follower_data, follower_time = perf_counter(follower_getter, USER_NAME)

    for index in range(len(total_loc) - 1):
        total_loc[index] = "{:,}".format(total_loc[index])

    # Generate the Markdown file instead of SVGs
    generate_markdown(
        "README.md",
        age_data,
        "{:,}".format(commit_data),
        "{:,}".format(star_data),
        repo_data,
        contrib_data,
        "{:,}".format(follower_data),
        total_loc[:-1],
    )

    total_time = (
        user_time
        + age_time
        + loc_time
        + commit_time
        + star_time
        + repo_time
        + contrib_time
        + follower_time
    )
    print(f"Total function time: {total_time:.4f} s")

    print("Total GitHub GraphQL API calls:", "{:>3}".format(sum(QUERY_COUNT.values())))
    for funct_name, count in QUERY_COUNT.items():
        print("{:<28}".format("   " + funct_name + ":"), "{:>6}".format(count))
