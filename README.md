# InsightFlow AI — Agentic Sales Data Analyst

An AI-powered, local-first sales data analysis assistant that transforms natural-language questions into structured analysis workflows and evidence-based business insights.

InsightFlow AI combines deterministic Python analysis tools with a locally hosted Large Language Model (LLM) to understand user questions, plan approved tool executions, perform data analysis, and generate responses grounded in actual dataset results.

## Project Overview

Analysing sales data often involves writing queries, performing calculations, and interpreting results manually. InsightFlow AI aims to simplify this process by allowing users to interact with their sales datasets through natural-language questions.

The application follows a controlled agentic workflow:

1. Accept a sales dataset in CSV format.
2. Understand the user's analytical question.
3. Create a structured analysis plan when required.
4. Validate the plan against an approved list of tools.
5. Execute the selected Python analysis tools.
6. Generate a natural-language response based on the results.
7. Record execution details for monitoring and evaluation.

## Application Screenshots

### 1. Overview Dashboard

Provides a summary of sales performance, including total revenue, units sold, product performance, and regional revenue.

![InsightFlow AI Overview](docs/images/overview.png)

### 2. Revenue Analysis

Explore revenue performance across different products and regions through interactive visualizations.

![Revenue Analysis](docs/images/revenue-analysis.png)

### 3. Data Quality

Examine dataset quality, including missing values, duplicate records, invalid units, and invalid prices.

![Data Quality](docs/images/data-quality.png)

### 4. AI Analyst

Interact with the AI analyst using natural-language questions to perform sales analysis and receive data-grounded responses.

![InsightFlow AI Analyst](docs/images/ai-analyst.png)

### 5. Execution Monitor

Monitor agent execution steps, tool statuses, workflow progress, and execution durations.

![Execution Monitor](docs/images/execution-monitor.png)

### 6. Agent Evaluation

Review the agent's performance against benchmark questions and evaluation metrics.

![Agent Evaluation](docs/images/agent-evaluation.png)

### 7. Insights & Recommendations

Generates business insights and evidence-based recommendations from product performance, regional revenue, sales volume, and data-quality analysis.

![Insights and Recommendations](docs/images/insights.png)

### 8. About Project

Provides an overview of InsightFlow AI, including its objectives, key features, architecture, technologies, and project limitations.

![About InsightFlow AI](docs/images/about.png)

## Key Features

- **Natural-language analysis:** Ask questions about sales datasets using everyday language.
- **Local LLM integration:** Uses Ollama with Qwen 2.5 (3B) for local language-model operations.
- **Structured planning:** Converts analytical requests into structured plans when planning is required.
- **Controlled tool execution:** Executes predefined Python functions instead of allowing arbitrary code execution.
- **Multi-step workflows:** Coordinates multiple analysis stages to answer broader analytical questions.
- **Revenue analysis:** Calculates total revenue and breaks it down by product and region.
- **Product analysis:** Identifies best-selling products and compares product revenue.
- **Regional comparison:** Compares revenue across different regions.
- **Data-quality assessment:** Detects missing values, duplicate records, invalid units, and invalid prices.
- **Business insights and recommendations:** Generates evidence-based observations and recommendations from analytical results.
- **Execution monitoring:** Tracks workflow stages, tool statuses, and execution durations.
- **Agent evaluation:** Evaluates agent responses against a predefined benchmark.
- **Interactive dashboard:** Provides a Streamlit interface for exploring datasets and analytical results.
- **Session-based caching:** Reuses generated insights for the current dataset during dashboard navigation.

## Architecture

InsightFlow AI follows a hybrid agentic architecture combining deterministic intent handling, local LLM-based planning, validated tool execution, and structured analysis workflows.

The application uses approved Python tools to perform calculations and uses the language model to support question understanding, planning, and response generation.

```text
                  User
                   |
                   v
           Streamlit Dashboard
                   |
                   v
               AI Analyst
                   |
                   v
          Question Understanding
                   |
                   v
           Local LLM Planner
          (Ollama / Qwen 2.5)
                   |
                   v
             Plan Validation
                   |
                   v
          Approved Tool Executor
                   |
          +--------+--------+
          |        |        |
          v        v        v
       Revenue  Product  Data Quality
       Analysis Analysis   Checks
          |        |        |
          +--------+--------+
                   |
                   v
           Result Generation
                   |
                   v
        Grounded Natural-language
                Response
                   |
                   v
            Execution Trace
```

## Technology Stack

| Area | Technologies |
|---|---|
| Programming language | Python |
| Data processing | Pandas, NumPy |
| AI / Language models | Ollama, Qwen 2.5 (3B) |
| Agent architecture | Structured planning, approved tool execution, workflow orchestration |
| Dashboard | Streamlit |
| Visualization | Matplotlib, Plotly |
| Testing | Pytest |
| Version control | Git, GitHub |

## Example Questions

Users can ask questions such as:

- What is the total revenue?
- Which product generates the most revenue?
- What is the best-selling product?
- Compare revenue across all regions.
- Compare revenue between Kandy and Galle.
- Which region generates the most revenue?
- Check the dataset for quality issues.
- Give me an overall analysis of the sales data.

## Getting Started

### Prerequisites

- Python 3.12
- Git
- Ollama
- Qwen 2.5 (3B) model

### 1. Clone the repository

```bash
git clone https://github.com/Thashmila-Dewmini/insightflow-ai
cd insightflow-ai
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up Ollama

Ollama is a separate application and is not installed through `requirements.txt`.

Install Ollama independently, then download the required language model:

```bash
ollama pull qwen2.5:3b
```

Ensure that the Ollama service is running before starting the application.

### 5. Run the application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal to access the dashboard.

## Testing

InsightFlow AI uses Pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest test/ -v
```

### Latest Test Results

- **Total tests:** 126
- **Passed:** 126
- **Failed:** 0

All 126 automated tests passed successfully.

The test suite covers:

- Agent question understanding and routing
- Analysis tool calculations
- Structured planning and tool execution
- Multi-step analysis and workflows
- Regional and product comparisons
- Conversation context handling
- Insight and recommendation generation
- Visualization generation
- Execution tracing and failure handling
- Agent evaluation benchmarks

## Project Structure

```text
insightflow-ai/
│
├── app.py
├── main.py
├── requirements.txt
├── .gitignore
│
├── docs/
│   ├── images/
│   │   ├── overview.png
│   │   ├── revenue-analysis.png
│   │   ├── data-quality.png
│   │   ├── ai-analyst.png
│   │   ├── execution-monitor.png
│   │   ├── agent-evaluation.png
│   │   ├── insights.png
│   │   └── about.png
│   └── architecture.md
│
├── data/
│   └── sample_sales.csv
│
├── pages/
│   ├── about.py
│   ├── agent_evaluation.py
│   ├── ai_analyst.py
│   ├── data_quality.py
│   ├── execution_monitor.py
│   ├── insights.py
│   ├── overview.py
│   └── revenue_analysis.py
│
├── scripts/
│   ├── manual_tests
│   │   ├── check_analysis_tools.py
│   │   ├── check_executor.py
│   │   ├── check_planner.py
│   │   └── check_response.py
│   └── conversation_demo.py
│
├── src/
│   ├── agent.py
│   ├── agent_evaluation.py
│   ├── agent_trace.py
│   ├── analysis_tools.py
│   ├── conversation_context.py
│   ├── dashboard_utils.py
│   ├── insight_generator.py
│   ├── multi_step_analysis.py
│   ├── planner.py
│   ├── recommendation_generator.py
│   ├── response_generator.py
│   ├── tool_executor.py
│   ├── visualization.py
│   └── workflow_engine.py
│
└── test/
    ├── test_agent.py
    ├── test_agent_evaluation.py
    ├── test_agent_trace.py
    ├── test_agent_trace_integration.py
    ├── test_analysis_tools.py
    ├── test_conversation_context.py
    ├── test_insight_generator.py
    ├── test_multi_step_agent.py
    ├── test_multi_step_analysis.py
    ├── test_planned_agent.py
    ├── test_product_comparison.py
    ├── test_recommendation_generator.py
    ├── test_visualization.py
    ├── test_workflow_agent.py
    ├── test_workflow_engine.py
    └── test_workflow_failure_handling.py
```

## Design Principles

- **Local-first:** Uses a locally hosted language model for AI operations.
- **Controlled execution:** Only predefined and validated tools can be executed.
- **Grounded responses:** Analytical answers are based on actual tool outputs.
- **Modular architecture:** Separates planning, execution, analysis, and response generation.
- **Testability:** Validates individual components and complete agent workflows.
- **Observability:** Records execution steps and workflow outcomes.

## Current Status

InsightFlow AI currently includes natural-language analysis, structured planning, approved-tool execution, multi-step workflows, product and regional analysis, data-quality assessment, business insights and recommendations, an interactive Streamlit dashboard, agent evaluation, and execution monitoring.

The project is an ongoing learning and portfolio project. Potential future improvements include support for additional dataset formats, expanded analytical capabilities, and more advanced agent evaluation.

## Author

**Thashmila Dewmini**

BSc (Hons) Computer Science Graduate

Interested in Artificial Intelligence, Machine Learning and Agentic AI.
