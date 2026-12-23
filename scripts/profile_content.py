"""Everything on the profile that is written by hand. Edit here, then run build_cards.py."""
from datetime import date

LOGIN = "LuminiteTime"
NAME = "MIKHAIL"
TAGLINE = "Java Backend Developer · Data Platform"
LOCATION = "Innopolis"

# Newest first: the first entry is drawn as HEAD.
ABOUT = [
    (date(2026, 12, 22), "shipping auto-retry, a Claude Code mod for bad networks"),
    (date(2026, 11, 15), "wrote a macOS network guard in Swift"),
    (date(2026, 10, 29), "connected Claude Code sessions to Telegram"),
    (date(2026, 4, 10), "built a realtime document editor at MTS True Tech Hack"),
    (date(2025, 9, 3), "wrote a compiler to WebAssembly in Java"),
    (date(2023, 9, 1), "init: backend developer, Innopolis University"),
]

# (icon id in assets/data/icons.json, label)
STACK = [
    ("openjdk", "Java"), ("scala", "Scala"), ("kotlin", "Kotlin"), ("python", "Python"),
    ("spring", "Spring"), ("hibernate", "Hibernate"), ("graphql", "GraphQL"), ("fastapi", "FastAPI"),
    ("apachespark", "Spark"), ("trino", "Trino"), ("lakehouse", "Lakehouse"), ("apacheairflow", "Airflow"),
    ("apachekafka", "Kafka"), ("rabbitmq", "RabbitMQ"), ("postgresql", "Postgres"), ("mongodb", "MongoDB"),
    ("redis", "Redis"), ("cplusplus", "C++"), ("docker", "Docker"), ("kubernetes", "Kubernetes"),
    ("nginx", "Nginx"), ("prometheus", "Prometheus"), ("grafana", "Grafana"), ("githubactions", "Actions"),
]

# (owner/repo, description, main language, other tech)
PROJECTS = [
    ("IU-Capstone-Project-2025/open-labs-share",
     "Learning platform where experts publish labs and students get peer reviews.",
     "Java", ["Python", "Go", "JavaScript"]),
    ("LuminiteTime/Tournament-Microservice",
     "Table tennis tournaments: players, matches, tables and elimination brackets.",
     "Java", ["PostgreSQL", "Swagger", "Docker"]),
    ("motor-screwdriver/mts-true-tech-hack-26",
     "WikiLive: team documents edited together in real time over CRDT.",
     "TypeScript", ["Java", "CRDT", "Docker"]),
    ("Linch-JG/Distributed-Log-Analysis-Framework",
     "MapReduce framework that processes and aggregates logs across nodes.",
     "Python", ["Go", "Java", "TypeScript"]),
    ("LuminiteTime/Compilers-Construction-Hmm",
     "Compiler for a custom imperative language: JavaCC parser, AST, WebAssembly.",
     "Java", ["JavaCC", "WebAssembly"]),
    ("LuminiteTime/screen-studio-director",
     "Agent skill that records and edits product demos in Screen Studio.",
     "Python", ["macOS", "Shell"]),
]

# (icon id, label, url)
LINKS = [
    ("telegram", "Telegram", "https://t.me/luminais"),
    ("github", "GitHub", f"https://github.com/{LOGIN}"),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/mikhailtrifonov28"),
    ("globe", "Website", "https://luminais.tech/"),
]
