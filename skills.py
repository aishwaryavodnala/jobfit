"""Skill taxonomy used to pull skills out of free text.

Each canonical skill maps to the aliases that mean the same thing, so
"Postgres", "PostgreSQL" and "psql" all count as one skill. Add to this
dictionary to teach the matcher new skills.
"""

SKILLS = {
    # Languages
    "Python": ["python", "python3"],
    "JavaScript": ["javascript", "js", "es6"],
    "TypeScript": ["typescript", "ts"],
    "Java": ["java"],
    "C": ["c language", "c programming", r"(?-i:(?<![\w.])C(?![\w+#]))"],
    "C++": ["c++", "cpp"],
    "Go": ["golang", "go lang"],
    "Rust": ["rust"],
    "SQL": ["sql"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "Bash": ["bash", "shell scripting"],

    # Backend
    "Flask": ["flask"],
    "Django": ["django"],
    "FastAPI": ["fastapi"],
    "Node.js": ["node.js", "nodejs", "node"],
    "Express": ["express.js", "expressjs"],
    "REST APIs": ["rest api", "rest apis", "restful", "rest/json"],
    "GraphQL": ["graphql"],
    "Microservices": ["microservices", "microservice"],

    # Frontend
    "React": ["react", "react.js", "reactjs"],
    "Next.js": ["next.js", "nextjs"],
    "Vue": ["vue", "vue.js"],
    "Tailwind CSS": ["tailwind", "tailwindcss"],

    # Data stores
    "PostgreSQL": ["postgresql", "postgres", "psql"],
    "MySQL": ["mysql"],
    "SQLite": ["sqlite"],
    "MongoDB": ["mongodb", "mongo"],
    "Redis": ["redis"],
    "SQLAlchemy": ["sqlalchemy"],
    "Elasticsearch": ["elasticsearch"],
    "Vector databases": ["vector database", "vector db", "pinecone", "pgvector", "weaviate", "qdrant"],

    # AI / ML
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning"],
    "NLP": ["nlp", "natural language processing"],
    "LLMs": ["llm", "llms", "large language model", "large language models", "gpt", "openai", "claude", "gemini"],
    "Prompt engineering": ["prompt engineering", "prompting"],
    "RAG": ["rag", "retrieval augmented generation", "retrieval-augmented generation"],
    "Embeddings": ["embedding", "embeddings"],
    "LangChain": ["langchain"],
    "TensorFlow": ["tensorflow"],
    "Keras": ["keras"],
    "PyTorch": ["pytorch", "torch"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "pandas": ["pandas"],
    "NumPy": ["numpy"],

    # Infra / tooling
    "Git": ["git", "github", "gitlab"],
    "Docker": ["docker", "containers"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services", "ec2", "s3", "lambda"],
    "GCP": ["gcp", "google cloud"],
    "Azure": ["azure"],
    "CI/CD": ["ci/cd", "ci cd", "github actions", "jenkins"],
    "Linux": ["linux", "unix"],
    "Testing": ["unit testing", "unit tests", "pytest", "jest", "test-driven", "tdd"],

    # Fundamentals
    "Data Structures & Algorithms": ["data structures", "algorithms", "dsa"],
    "System design": ["system design", "distributed systems", "scalable systems"],
    "OOP": ["object-oriented", "object oriented", "oop", "oops"],
    "DBMS": ["dbms", "database management"],
}
