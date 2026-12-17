from main import load_dataset
from src.planner import create_analysis_plan
from src.tool_executor import execute_analysis_plan
from src.response_generator import generate_analysis_response


# Load dataset
df = load_dataset("data/sample_sales.csv")

# User question
question = (
    "Compare revenue across products and regions. "
    "Also check the dataset for missing values and duplicates."
)

# Step 1: Generate plan
plan = create_analysis_plan(question)

# Step 2: Execute plan
execution_results = execute_analysis_plan(plan, df)

# Step 3: Generate final response
answer = generate_analysis_response(
    question,
    execution_results,
)

print("\nInsightFlow AI Analysis")
print("=======================")
print(answer)
