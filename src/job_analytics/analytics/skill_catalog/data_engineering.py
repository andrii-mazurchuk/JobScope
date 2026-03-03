from .base import Skill, SkillCatalog


DATA_ENGINEERING = SkillCatalog(
    name="data_engineering",
    skills=[
        Skill("spark", ["spark", "pyspark"]),
        Skill("airflow", ["airflow"]),
        Skill("etl", ["etl"]),
        Skill("data warehouse", ["data warehouse", "dwh"]),
        Skill("dbt", ["dbt"]),
        Skill("snowflake", ["snowflake"]),
        Skill("bigquery", ["bigquery"]),
    ],
)