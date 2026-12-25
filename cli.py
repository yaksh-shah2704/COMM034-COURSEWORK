
import argparse

from text_analysis import (
    analyze_file,
    export_results_to_json
)


def main():
    parser = argparse.ArgumentParser(
        description="Quillnexa - Intelligent Text Analysis Engine"
    )

    parser.add_argument(
        "input_file",
        help="Path of the text file to analyse"
    )

    parser.add_argument(
        "--output",
        default="results/analysis.json",
        help="Path for exporting JSON results"
    )

    args = parser.parse_args()

    try:
        results = analyze_file(args.input_file)

        export_results_to_json(
            results,
            args.output
        )

        print("\n" + "=" * 55)
        print("             QUILLNEXA TEXT INTELLIGENCE")
        print("=" * 55)

        print(f"\nFile analysed: {results['filename']}")

        print("\nTOP 50 WORDS")
        for word, count in results["word_frequency"]["top_words"]:
            print(f"{word:<25} {count}")

        print("\nTOP 30 SENTENCE-START WORDS")
        for item in results["sentence_starts"]["top_starts"]:
            print(
                f"{item['word']:<25} "
                f"{item['count']} occurrences "
                f"({item['percentage']}%)"
            )

        print("\nSENTENCE STATISTICS")
        for metric, value in results["sentence_statistics"].items():
            print(f"{metric.replace('_', ' ').title():<25} {value}")

        print("\n" + "=" * 55)
        print("Analysis completed successfully!")
        print(f"JSON report saved to: {args.output}")
        print("=" * 55)

    except (FileNotFoundError, ValueError, OSError) as error:
        parser.exit(1, f"\nError: {error}\n")


if __name__ == "__main__":
    main()