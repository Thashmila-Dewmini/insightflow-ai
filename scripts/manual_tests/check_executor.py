from main import load_dataset
from src.planner import create_analysis_plan
from src.tool_executor import execute_analysis_plan



# Load the sample dataset
df = load_dataset("data/sample_sales.csv")

# Ask the LLM to create a plan
question = (
    "Compare revenue across products and regions. "
    "Also check the dataset for missing values and duplicates."
)

plan = create_analysis_plan(question)

# Execute the generated plan
execution_results = execute_analysis_plan(plan, df)

print("\nExecution Results")
print("-----------------")

print("Goal:", execution_results["goal"])
print("Tasks completed:", execution_results["tasks_completed"])

for tool_name, result in execution_results["results"].items():

    print(f"\nTool: {tool_name}")
    print("Result:")

    print(result)