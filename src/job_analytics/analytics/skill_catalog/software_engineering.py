from .base import Skill, SkillCatalog


SOFTWARE_ENGINEERING = SkillCatalog(
    name="software_engineering",
    skills=[
        Skill("python", ["python"]),
        Skill("java", ["java"]),
        Skill("javascript", ["javascript", "js"]),
        Skill("typescript", ["typescript", "ts"]),
        Skill("csharp", ["c#", "csharp", "c\\s*sharp"]),
        Skill("cpp", ["c\\+\\+", "cpp"]),
        Skill("sql", ["sql", "postgresql", "mysql", "mssql"]),
        Skill("aws", ["aws", "amazon web services"]),
        Skill("azure", ["azure"]),
        Skill("gcp", ["gcp", "google cloud"]),
        Skill("docker", ["docker"]),
        Skill("kubernetes", ["kubernetes", "k8s"]),
        Skill("linux", ["linux"]),
        Skill("git", ["git", "github", "gitlab"]),
        Skill("rest", ["rest", "rest api", "api"]),
    ],
)