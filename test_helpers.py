# from text_analysis import extract_words, split_sentences

# sample_text = "Python is GREAT! Python's useful."

# print("Extracted words:")
# print(extract_words(sample_text))

# print("\nDetected sentences:")
# print(split_sentences(
#     "Python is useful. Cloud is scalable! Is this working?"
# ))


# from text_analysis import get_top_words

# results = get_top_words("sample1.txt")

# print("Total words:", results["total_words"])
# print("Words after filtering:", results["filtered_words"])
# print("Unique words:", results["unique_words"])

# print("\nTop words:")
# for word, count in results["top_words"]:
#     print(f"{word}: {count}")

# from text_analysis import get_sentence_starts

# results = get_sentence_starts("sample1.txt")

# print("Total sentences:", results["total_sentences"])

# print("\nTop sentence-start words:")

# for item in results["top_starts"]:
#     print(
#         f"{item['word']}: {item['count']} "
#         f"({item['percentage']}%)"
#     )

# from text_analysis import get_sentence_statistics

# results = get_sentence_statistics("sample1.txt")

# print("Sentence Statistics")
# print("-------------------")

# for metric, value in results.items():
#     print(f"{metric.replace('_', ' ').title()}: {value}")

from text_analysis import analyze_file

results = analyze_file("sample1.txt")

print("=" * 50)
print("          QUILLNEXA TEXT ANALYSIS")
print("=" * 50)

print("\nFILE:", results["filename"])

print("\n1. TOP WORDS")
for word, count in results["word_frequency"]["top_words"]:
    print(f"   {word:<20} {count}")

print("\n2. SENTENCE START WORDS")
for item in results["sentence_starts"]["top_starts"]:
    print(
        f"   {item['word']:<20} "
        f"{item['count']} ({item['percentage']}%)"
    )

print("\n3. SENTENCE STATISTICS")
for metric, value in results["sentence_statistics"].items():
    print(f"   {metric.replace('_', ' ').title():<25} {value}")

print("\n" + "=" * 50)
print("          ANALYSIS COMPLETED")
print("=" * 50)