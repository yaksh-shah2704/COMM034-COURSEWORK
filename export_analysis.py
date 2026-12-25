from text_analysis import (
    analyze_file,
    export_results_to_json
)

results = analyze_file("sample1.txt")

output_file = export_results_to_json(
    results,
    "results/sample1_analysis.json"
)

print("Analysis exported successfully!")
print("Output:", output_file)