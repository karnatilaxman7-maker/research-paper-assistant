import time
from paper_agent import ask

MISSING = ["not found", "no mention", "not mentioned", "no data", "no information",
           "none of the papers", "do not discuss", "does not discuss", "not discuss","do not contain","does not contain","not contain"]

tests = [
    ("What are the two stages in the EWS-AI pipeline?", ["isolation forest", "xgboost"], False),
    ("Which classifiers does outbreak_detection.pdf use?", ["gbm", "lrm", "knn", "svm"], False),
    ("What is the price of rice?", MISSING, True),
    ("What data sources does EWS-AI use?", ["who", "era5", "google trends"], False),
    ("What LLM does EWS-AI use as its reasoning layer?", ["gemini"], False),
    ("How many diseases does EWS-AI cover?", ["10"], False),
    ("What spatial index does EWS-AI use for map lookups?", ["kd"], False),
    ("Which paper uses catch22 features?", ["outbreak_detection"], False),
    ("Which paper uses the Conv1d+SE model?", ["deep_learning_warning"], False),
    ("Which of the three papers is a survey or review?", ["ews_ai"], False),
    ("What is the CEO's name?", MISSING, True),
    ("Who won the football world cup?", MISSING, True),
    ("How do the classifiers in outbreak_detection.pdf differ from the models in deep_learning_warning.pdf?", ["gbm", "lstm"], False),
    ("Which paper uses Isolation Forest?", ["ews_ai"], False),
]

score = 0
lines = []
for question, keywords, expect_missing in tests:
    answer = ask(question).lower()
    if expect_missing:
        ok = any(k in answer for k in keywords)
    else:
        ok = all(k in answer for k in keywords)
    score += ok
    line = f"{'PASS' if ok else 'FAIL'} | {question}"
    print(line)
    lines.append(line)
    if not ok:
        lines.append("    ANSWER: " + answer[:300].replace("\n", " "))
    time.sleep(10)

summary = f"Score: {score}/{len(tests)}"
print(summary)
open("results.txt", "w", encoding="utf-8").write("\n".join(lines + [summary]))