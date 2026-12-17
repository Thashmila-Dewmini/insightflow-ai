from src.planner import create_analysis_plan


question = (
    "Compare revenue across products and regions. "
    "Also check the dataset for missing values and duplicates."
)

plan = create_analysis_plan(question)

print("\nGenerated Analysis Plan")
print("-----------------------")
print("Goal:", plan["goal"])

for index, step in enumerate(plan["steps"], start=1):
    print(f"\nStep {index}")
    print("Tool:", step["tool"])
    print("Reason:", step["reason"])
