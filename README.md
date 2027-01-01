<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg" />
  <img src="assets/header-light.svg" width="100%" alt="Vimal Dharshan N, AI Data Engineer. I build the data and retrieval systems behind AI products, and measure whether they work. Ingest, index, retrieve, answer, evaluate." />
</picture>

[Portfolio](https://vimaldharshan.oldschooltechy.in/) · [LinkedIn](https://www.linkedin.com/in/vimal-dharshan-n/) · [X](https://x.com/vimaldharshan_)

### Now

- **Building crawlgate**, a production data pipeline for AI training data, in the open: Common Crawl in, versioned datasets out, with quality and eval gates that can refuse to publish. A 14-part LinkedIn series, one post every 2 days. Python, Dagster, Polars, DuckDB.
- **Shipped [rag-rs](https://github.com/VimalDharshan/rag-rs)**, a permissions-aware RAG engine in Rust: hybrid retrieval over Qdrant and tantivy, cited answers, and an eval suite in CI where any permission leak fails the build. Open source since 16 Dec 2026.
- **Wrote** [I built a RAG system in Rust and measured everything](https://www.linkedin.com/pulse/i-built-rag-system-rust-measured-everything-most-my-wins-n-hau8c/), the article that sums up my 14-part LinkedIn series on building a production AI agent in Rust. Every number comes from rag-rs.
- **Working** at Home Ideas Technologies on AI assistant search and the data pipelines that feed it.

### Open source

Five merged pull requests to [rust-genai](https://github.com/jeremychone/rust-genai), a Rust multi-provider LLM library: keyless support for OpenAI-compatible and Responses endpoints, a fix for rejected OpenCode Go requests, and fixes for cut-off OpenAI and Gemini streams that looked like complete answers. &nbsp;[![GitHub stars](https://img.shields.io/github/stars/jeremychone/rust-genai?style=social)](https://github.com/jeremychone/rust-genai)

| PR | What it does | Merged |
|---|---|---|
| [#420](https://github.com/jeremychone/rust-genai/pull/420) | Lets custom OpenAI-compatible endpoints run without an API key (`AuthData::None`), for chat and embeddings | Dec 2026 |
| [#421](https://github.com/jeremychone/rust-genai/pull/421) | Fixes every OpenCode Go chat request failing with HTTP 400, by sending the required `x-opencode-session` header | Dec 2026 |
| [#422](https://github.com/jeremychone/rust-genai/pull/422) | A Responses stream that is cut off now ends with an error instead of looking like a complete answer | Dec 2026 |
| [#437](https://github.com/jeremychone/rust-genai/pull/437) | A Gemini stream that stops without a finish reason now ends with an error instead of looking like a complete answer | Dec 2026 |
| [#461](https://github.com/jeremychone/rust-genai/pull/461) | Chat and embeddings share one keyless check, and the Responses adapter now allows keyless endpoints too | Dec 2026 |

### Research

- [*Mental Health Data Analysis using Deep learning based Methods*](https://ieeexplore.ieee.org/document/11167052), CONIT 2025, IEEE.
- [*Machine Learning Classifiers for Disease Diagnosis Using Wrist Pulse Signal*](https://ieeexplore.ieee.org/document/11307835), i-PACT 2025, IEEE.

### Stack

**Languages** Rust · Python · SQL · TypeScript<br />
**Data and retrieval** Qdrant · tantivy · PostgreSQL · Redis · Neo4j · BigQuery<br />
**Services** axum · tokio · FastAPI · Node.js<br />
**ML** TensorFlow · scikit-learn · Pandas

### Certifications

[![Google Cloud: Build a Data Warehouse with BigQuery](https://img.shields.io/badge/Google_Cloud-Build_a_Data_Warehouse_with_BigQuery-4285F4?logo=googlecloud&logoColor=white)](https://www.credly.com/badges/38fc8ad1-a337-4c0c-b78d-3c00d39adb9b/public_url)

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/pulse-dark.svg" />
  <img src="assets/pulse-light.svg" width="100%" alt="Merged pull requests per day over the last 12 weeks, with totals." />
</picture>

<sub>M.Tech Data Science, Amrita School of AI.</sub>
