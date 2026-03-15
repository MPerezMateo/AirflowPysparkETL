# Project Setup and Usage

This project runs a complete data pipeline using **Docker**, **Airflow**, and a simulated **B2B database environment**. Follow the steps below to get everything running locally.

---

# 🚀 Getting Started

## 1. Clone and Run the Project

Clone the repository and start the containers:

```bash
docker-compose up
```

This command will:

* Build and start all required containers
* Initialize the environment defined in `docker-compose.yml`
* Launch the **Airflow UI**
* Automatically run a **fake data generation script**

---

# 🌐 Accessing Airflow

Once the containers are running, you can access the Airflow interface at:

```
http://localhost:8080
```

From the Airflow UI:

1. Locate the DAG for the project.
2. Click the **▶ Play button** to trigger the ETL pipeline.

---

# 🗄️ Working with the Source Database

The project includes a **B2B source database** container named `b2b_origin_database`.

## List Tables

To verify that all tables were created correctly:

```bash
docker exec -it b2b_origin_database psql -U miguel_admin -d b2b_db -c "\dt"
```

---

## Run Queries (Interactive Mode)

```bash
docker exec -it b2b_origin_database psql -U miguel_admin -d b2b_db
```

---

## Run Queries (Non-Interactive)

Example query:

```bash
docker exec -it b2b_origin_database psql -U miguel_admin -d b2b_db -c "SELECT * FROM products LIMIT 5;"
```

---

# 🎯 Querying the Target Database

To inspect the **target database** after the ETL process runs:

```bash
docker exec -it target_database psql -U miguel_admin -d targetDB
```

---

# 📂 Project Structure

The project is organized to support a **Medallion Architecture (Bronze → Silver → Gold)**.

```
scripts/
│
├── etls/
│   ├── bronze/
│   ├── silver/
│   └── gold/
│
├── fakers/
│   └── Fake data generation scripts
│
└── utils/
    └── Shared utilities and reusable functions
```

### Folder Descriptions

* **etls/**
  Contains the ETL logic structured using the **Medallion architecture**:

  * **Bronze** – Raw ingestion layer
  * **Silver** – Cleaned and standardized data
  * **Gold** – Business-ready data models

* **fakers/**
  Python scripts used to generate **synthetic data** for testing the pipeline.

* **utils/**
  Shared helper functions and reusable components used across ETL scripts.

---

# 📁 Root Directories

At the project root you will also find:

* **assets/**
  Input and output files used by the pipeline.

* **logs/**
  Contains **Airflow logs** generated during DAG execution.

---

# ✅ Summary Workflow

1. Run `docker-compose up`
2. Wait for containers to initialize
3. Access Airflow at `http://localhost:8080`
4. Trigger the DAG
5. Inspect source and target databases using `docker exec`

---

# 🧪 Development Notes

* Fake data is generated automatically on startup.
* The ETL pipeline follows a **Bronze → Silver → Gold** transformation model.
* All database interactions can be inspected via Docker container shells.

---
