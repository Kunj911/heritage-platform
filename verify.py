import sys
results = []

for mod in ["sqlalchemy", "asyncpg", "fastapi", "redis", "boto3", "dotenv"]:
    try:
        __import__(mod)
        results.append(f"{mod}: OK")
    except Exception as e:
        results.append(f"{mod}: FAILED ({e})")

with open("c:/Users/Kunj Mistry/Desktop/studies/Fittree/family heritage/heritage-monorepo/python_version.txt", "w") as f:
    f.write("\n".join(results) + "\n")
